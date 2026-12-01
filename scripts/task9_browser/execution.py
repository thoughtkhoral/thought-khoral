"""Bound local subprocesses and execute an immutable reviewed Compose render."""
from copy import deepcopy
from datetime import datetime
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import tempfile

from .gates import FrozenInputs, require
from .lease import LEASE_ENV, verify_entrypoint

EXPIRY = 'THOUGHT_KHORAL_CODEX_ADMISSION_EXPIRES_AT'


class BoundedCommands:
    def __init__(self, deadline=None, environment=None):
        self.deadline = deadline
        self.environment = environment

    def run(self, argv, *, timeout=20, shutdown=False, data=None, check=True):
        if self.deadline is not None:
            timeout = self.deadline.timeout(timeout, shutdown=shutdown)
        with subprocess.Popen(argv, stdin=subprocess.PIPE if data is not None else subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=self.environment,
                              start_new_session=True) as process:
            try:
                stdout, stderr = process.communicate(data, timeout=timeout)
            except BaseException as error:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait(timeout=2)
                if isinstance(error, subprocess.TimeoutExpired):
                    raise TimeoutError('local command exceeded its deadline') from None
                raise
            result = subprocess.CompletedProcess(argv, process.returncode, stdout, stderr)
            if check:
                require(not result.returncode, f'{Path(argv[0]).name} exited with status {result.returncode}')
            return result


def engine_runtime_limit(deadline, startup_budget):
    now = deadline.clock()
    latest_start = now + startup_budget
    seconds = math.floor(deadline.end - latest_start)
    require(startup_budget > 0 and seconds > 0, 'no time to install a bounded engine runtime')
    return seconds, latest_start


def write_private(path, value):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(value)


def publish_private(path, value, *, before_publish=None):
    """Make complete contents visible to a polling reader without replacing a receipt."""
    with tempfile.TemporaryDirectory(prefix='.handoff-', dir=path.parent) as temporary:
        staged = Path(temporary) / path.name
        write_private(staged, value)
        if before_publish is not None:
            before_publish()
        os.link(staged, path)


class ComposeSnapshot:
    def __init__(self, reviewed, path, worker=None, *, leased_services=()):
        self.reviewed = deepcopy(reviewed)
        self.path = path
        self.worker = worker
        self.leased_services = frozenset(leased_services)
        self.frozen = None

    def bound_render(self, expiry):
        expected = deepcopy(self.reviewed)
        if self.worker is not None:
            expected['services'][self.worker]['environment'][EXPIRY] = expiry
        if self.leased_services:
            cutoff = datetime.fromisoformat(expiry)
            require(cutoff.utcoffset() is not None and cutoff.utcoffset().total_seconds() == 0,
                    'lease expiry requires UTC')
            epoch = str(int(cutoff.timestamp()))
            for name in self.leased_services:
                service = expected['services'][name]
                verify_entrypoint(service['entrypoint'])
                require(service['environment'][LEASE_ENV] == '0', 'reviewed lease field must be the placeholder')
                service['environment'][LEASE_ENV] = epoch
        return expected

    def freeze(self, rendered, expiry=None):
        expected = self.bound_render(expiry)
        require(rendered == expected, 'executing Compose data differs from reviewed input')
        # Compose interpolates values on every read, including already-rendered
        # files. Escape literal dollars so shell expressions survive reloading.
        def escape(value):
            if isinstance(value, str):
                return value.replace('$', '$$')
            if isinstance(value, list):
                return [escape(item) for item in value]
            if isinstance(value, dict):
                return {key: escape(item) for key, item in value.items()}
            return value
        write_private(self.path, json.dumps(escape(rendered)).encode())
        self.frozen = FrozenInputs.capture([self.path])

    def verify(self):
        require(self.frozen is not None, 'Compose input has not been frozen')
        self.frozen.verify()
