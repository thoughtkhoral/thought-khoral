from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from scripts.task9_browser.gates import GateError
from scripts.task9_browser.lifecycle import Deadline, supervise
from scripts.task9_browser.packet_evidence import BrowserEvidence, PacketEvidence, read_private_json


def write(path, data):
    path.write_text(json.dumps(data))
    path.chmod(0o600)


class PacketEvidenceTests(unittest.TestCase):
    def test_rejects_symlink_or_unshared_permission(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'input.json'
            write(path, {'marker':'valid'})
            self.assertEqual(read_private_json(path), {'marker':'valid'})
            link = path.with_suffix('.link')
            link.symlink_to(path)
            with self.assertRaises(OSError):
                read_private_json(link)
            path.chmod(0o644)
            with self.assertRaises(GateError):
                read_private_json(path)

    def test_active_observations_bound_to_ready_marker_and_attempt(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            evidence = BrowserEvidence(root)
            path = root/'browser-complete.json'
            report = {'attempt':'r1','fixtureHumans':['alice','bob'],'turnsSubmitted':0,'checks':{}}
            write(path, report)
            with self.assertRaises(GateError):
                evidence.browser_observations('r1')
            write(root/'ready-for-browser.marker', {'attempt':'r1'})
            write(path, report)
            self.assertEqual(evidence.browser_observations('r1'), report)
            with self.assertRaises(GateError):
                evidence.browser_observations('r2')

    def test_recovery_receipt_must_show_connected_room_for_active_challenge(self):
        with tempfile.TemporaryDirectory() as tmp:
            evidence = BrowserEvidence(Path(tmp))
            request = evidence.request_recovery('r1', datetime.now(timezone.utc) + timedelta(minutes=1))
            report = dict(request, connected=True, actor='bob')
            write(Path(tmp)/'browser-recovered.json', report)
            self.assertTrue(evidence.check_recovery(request))
            report['challenge']='wrong'
            write(Path(tmp)/'browser-recovered.json', report)
            with self.assertRaises(GateError):
                evidence.check_recovery(request)

    def test_database_observation_reports_safe_gate_for_failed_command_or_nonzero_counts(self):
        binding = object.__new__(PacketEvidence)
        binding.pg_id = 'fixture'

        def fail_command(*args, **kwargs):
            raise GateError('private output that must never enter a receipt')

        for run, gate in (
            (fail_command, 'database-probe-command'),
            (lambda *a, **kw: SimpleNamespace(stdout=b'private output'), 'database-probe-response'),
            (lambda *a, **kw: SimpleNamespace(stdout=b'{"conversations":1,"tasks":0}'), 'database-zero-work'),
        ):
            with self.subTest(gate=gate):
                commands = SimpleNamespace(run=run)
                operator = SimpleNamespace(
                    preflight=lambda: None,
                    arm_watchdog=lambda deadline: None,
                    start=lambda deadline: None,
                    sample=lambda deadline: binding.check_database_zero(commands),
                    set_ready=lambda ready: None,
                    shutdown=lambda *args: None,
                    verify_base=lambda deadline: None,
                    disarm_watchdog=lambda: None,
                )
                result = supervise(operator, lambda: Deadline(10, 2))
                self.assertEqual(result.failure_gate, gate)
                self.assertNotIn('private output', repr(result))
