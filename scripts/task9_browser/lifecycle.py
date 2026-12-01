"""Deadline and state transitions for a single supervised browser window."""
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import Enum
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

from .gates import ObservationFailure


class Phase(str, Enum):
    COMPLETE = 'complete'
    FAILED = 'failed'
    RECOVERY_FAILED = 'recovery-unverified'


@dataclass(frozen=True)
class Deadline:
    seconds: float
    recovery_seconds: float
    clock: object = time.monotonic
    end: float = field(init=False)
    expires_utc: datetime = field(init=False)

    def __post_init__(self):
        if not 0 < self.recovery_seconds < self.seconds:
            raise ValueError('window requires a positive work and recovery budget')
        object.__setattr__(self, 'end', self.clock() + self.seconds)
        object.__setattr__(self, 'expires_utc', datetime.now(timezone.utc) + timedelta(seconds=self.seconds))

    def timeout(self, maximum, *, shutdown=False, reserve=0):
        remaining = self.end - self.clock() - reserve
        if not shutdown:
            remaining -= self.recovery_seconds
        if remaining <= 0 or maximum <= 0:
            raise TimeoutError('window command budget exhausted')
        return min(maximum, remaining)

    @property
    def work_ends_utc(self):
        return self.expires_utc - timedelta(seconds=self.recovery_seconds)


@dataclass(frozen=True)
class Result:
    phase: Phase
    failure: str | None = None
    recovery_errors: dict = field(default_factory=dict)
    browser_observations: dict | None = None
    failure_gate: str | None = None
    recovery_gates: dict = field(default_factory=dict)

    @property
    def exit_code(self):
        return int(self.phase != Phase.COMPLETE)


@contextmanager
def termination_signals():
    """Record a signal once and give recovery its bounded opportunity to finish."""
    def interrupt(number, frame):
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        raise KeyboardInterrupt

    previous = {number: signal.signal(number, interrupt) for number in (signal.SIGINT, signal.SIGTERM)}
    try:
        yield
    finally:
        for number, handler in previous.items():
            signal.signal(number, handler)


def supervise(operator, deadline_factory):
    failure = None
    failure_gate = None
    recovery = {}
    recovery_gates = {}
    observations = None
    started = False
    phase = 'preflight'
    try:
        operator.preflight()
        deadline = deadline_factory()
        phase = 'watchdog'
        operator.arm_watchdog(deadline)
        phase = 'startup'
        started = True
        deadline.timeout(1)
        operator.start(deadline)
        deadline.timeout(1)
        phase = 'initial-sample'
        operator.sample(deadline)
        phase = 'observation'
        deadline.timeout(1)
        operator.set_ready(True)
        observed = operator.observe(deadline)
        if not isinstance(observed, dict) or not observed:
            raise ValueError('browser observations missing')
        phase = 'final-sample'
        deadline.timeout(1)
        operator.sample(deadline)
        deadline.timeout(1)
        observations = observed
    except BaseException as error:
        error_type = type(error).__name__
        if isinstance(error, ObservationFailure):
            error_type = error.error_type
            failure_gate = error.gate.value
        failure = f'{phase}: {error_type}'
    finally:
        if started:
            for name, action in (
                ('ready', lambda: operator.set_ready(False)),
                ('shutdown', lambda: operator.shutdown(deadline, failure is not None or bool(recovery))),
                ('base', lambda: operator.verify_base(deadline)),
            ):
                try:
                    action()
                    if name == 'base':
                        deadline.timeout(1, shutdown=True)
                except BaseException as error:
                    if isinstance(error, ObservationFailure):
                        recovery[name] = error.error_type
                        recovery_gates[name] = error.gate.value
                    else:
                        recovery[name] = type(error).__name__
            if not recovery:
                try:
                    operator.disarm_watchdog()
                except BaseException as error:
                    recovery['watchdog'] = type(error).__name__
    if recovery:
        return Result(Phase.RECOVERY_FAILED, failure, recovery, failure_gate=failure_gate,
                      recovery_gates=recovery_gates)
    if failure:
        return Result(Phase.FAILED, failure, failure_gate=failure_gate)
    return Result(Phase.COMPLETE, browser_observations=observations)


class Watchdog:
    """Start a separate process group. EOF triggers cleanup on parent loss."""
    def __init__(self, command, environment=None):
        self.environment = dict(os.environ if environment is None else environment)
        self.command = tuple(command)
        self.process = None

    def start(self, *, delay, timeout):
        if self.process is not None or min(delay, timeout) <= 0:
            raise ValueError('invalid watchdog start')
        self.process = subprocess.Popen(
            [sys.executable, '-m', 'scripts.task9_browser.watchdog', str(time.monotonic() + delay), str(timeout), *self.command],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True,
            cwd=Path(__file__).resolve().parents[2], env=self.environment,
        )
        # The child atomically writes one byte before waiting on the control pipe.
        import select
        readable, _, _ = select.select([self.process.stdout], [], [], 5)
        if not readable or self.process.stdout.read(1) != b'R':
            self.process.stdin.close()
            self.process.stdout.close()
            self.process.wait(timeout=timeout + 1)
            raise RuntimeError('shutdown watchdog did not arm')

    def disarm(self):
        if self.process.poll() is not None:
            raise RuntimeError('shutdown watchdog already fired')
        self.process.stdin.write(b'D')
        self.process.stdin.close()
        if self.process.wait(timeout=5) != 0:
            raise RuntimeError('shutdown watchdog did not disarm')
        self.process.stdout.close()
