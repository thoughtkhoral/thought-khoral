import tempfile
import unittest
from pathlib import Path

from scripts.task9_browser.gates import GateError, ObservationGate, observation_gate
from scripts.task9_browser.lifecycle import Deadline, Phase, Watchdog, supervise


class Fixture:
    def __init__(self, fail=()):
        self.fail = set(fail)
        self.events = []
        self.ready = False
        self.now = 0
        self.recovery = None
        self.samples = 0

    def record(self, name):
        self.events.append(name)
        if name in self.fail:
            raise RuntimeError(name)

    def preflight(self):
        self.record('preflight')

    def arm_watchdog(self, deadline):
        self.record('watchdog')

    def start(self, deadline):
        self.record('start')

    def sample(self, deadline):
        self.samples += 1
        self.record(f'sample-{self.samples}')

    def set_ready(self, ready):
        self.ready = ready
        self.events.append(f'ready-{ready}')

    def observe(self, deadline):
        self.record('observe')
        return {'fixtureBrowser': 'completed'}

    def shutdown(self, deadline, restore_original):
        self.recovery = restore_original
        self.record('stop')
        if self.ready:
            raise RuntimeError('ready during teardown')

    def verify_base(self, deadline):
        self.record('base')

    def disarm_watchdog(self):
        self.record('disarm')


class LifecycleTests(unittest.TestCase):
    def run_case(self, fixture):
        return supervise(fixture, lambda: Deadline(60, 15, lambda: fixture.now))

    def test_success_is_reported_after_final_sample_shutdown_and_base_check(self):
        fixture = Fixture()
        report = self.run_case(fixture)
        self.assertEqual(report.phase, Phase.COMPLETE)
        self.assertEqual(report.exit_code, 0)
        self.assertEqual(fixture.events, ['preflight', 'watchdog', 'start', 'sample-1', 'ready-True', 'observe', 'sample-2', 'ready-False', 'stop', 'base', 'disarm'])
        self.assertFalse(fixture.recovery)

    def test_no_mutation_when_preflight_or_watchdog_fails(self):
        for fault in ['preflight', 'watchdog']:
            with self.subTest(fault=fault):
                fixture = Fixture([fault])
                report = self.run_case(fixture)
                self.assertNotEqual(report.exit_code, 0)
                self.assertNotIn('start', fixture.events)
                self.assertNotIn('stop', fixture.events)

    def test_failure_at_any_active_phase_restores_original_base_and_exits_nonzero(self):
        for fault in ['start', 'sample-1', 'observe', 'sample-2']:
            with self.subTest(fault=fault):
                fixture = Fixture([fault])
                report = self.run_case(fixture)
                self.assertEqual(report.phase, Phase.FAILED)
                self.assertNotEqual(report.exit_code, 0)
                self.assertTrue(fixture.recovery)
                self.assertFalse(fixture.ready)
                self.assertIsNone(report.browser_observations)

    def test_shutdown_and_base_errors_remain_distinct_and_watchdog_stays_armed(self):
        fixture = Fixture(['stop', 'base'])
        report = self.run_case(fixture)
        self.assertEqual(report.phase, Phase.RECOVERY_FAILED)
        self.assertNotEqual(report.exit_code, 0)
        self.assertEqual(set(report.recovery_errors), {'shutdown', 'base'})
        self.assertNotIn('disarm', fixture.events)

    def test_recovery_gate_keeps_its_code_and_underlying_error_type(self):
        fixture = Fixture()

        def verify_base(deadline):
            with observation_gate(ObservationGate.DATABASE_ZERO):
                raise GateError('private fixture detail')

        fixture.verify_base = verify_base
        report = self.run_case(fixture)
        self.assertEqual(report.recovery_errors, {'base': 'GateError'})
        self.assertEqual(report.recovery_gates, {'base': 'database-zero-work'})
        self.assertNotIn('private fixture detail', repr(report))

    def test_deadline_or_missing_browser_observation_cannot_pass(self):
        for invalid in ('late','empty'):
            with self.subTest(invalid=invalid):
                fixture = Fixture()
                def observe(deadline):
                    if invalid == 'late':
                        fixture.now = 61
                        return {'fixtureBrowser':'late'}
                    return None
                fixture.observe = observe
                report = self.run_case(fixture)
                self.assertEqual(report.exit_code, 1)
                self.assertTrue(fixture.recovery)
                self.assertFalse(fixture.ready)
                self.assertIsNone(report.browser_observations)

    def test_cleanup_proceeds_after_controller_interrupt(self):
        fixture = Fixture()
        def interrupt(deadline):
            raise KeyboardInterrupt
        fixture.observe = interrupt
        report = self.run_case(fixture)
        self.assertNotEqual(report.exit_code, 0)
        self.assertTrue(fixture.recovery)
        self.assertIn('base', fixture.events)

    def test_timeout_is_bounded_by_work_and_shutdown_cutoffs(self):
        fixture = Fixture()
        deadline = Deadline(60, 15, lambda: fixture.now)
        fixture.now = 44
        self.assertEqual(deadline.timeout(30), 1)
        fixture.now = 45
        with self.assertRaises(TimeoutError):
            deadline.timeout(30)
        self.assertEqual(deadline.timeout(30, shutdown=True), 15)
        fixture.now = 60
        with self.assertRaises(TimeoutError):
            deadline.timeout(30, shutdown=True)

    def test_detached_watchdog_executes_shutdown_when_supervisor_does_not_disarm(self):
        with tempfile.TemporaryDirectory() as temp:
            marker = Path(temp) / 'stopped'
            code = 'from pathlib import Path; import sys; Path(sys.argv[1]).touch()'
            import sys
            watchdog = Watchdog([sys.executable, '-c', code, str(marker)])
            watchdog.start(delay=0.12, timeout=2)
            self.assertEqual(watchdog.process.wait(timeout=4), 0)
            self.assertTrue(marker.exists())
            watchdog.process.stdin.close()
            watchdog.process.stdout.close()
