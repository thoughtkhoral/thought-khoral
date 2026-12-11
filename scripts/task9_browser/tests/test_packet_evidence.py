from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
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
    def test_only_matching_terminal_mediator_records_are_quiescent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'mediator').mkdir()
            binding = object.__new__(PacketEvidence)
            binding.state_volume = 'volume'
            binding.probe_image = 'image'
            room = '11111111-1111-4111-8111-111111111111'
            task = '22222222-2222-4222-8222-222222222222'
            path = root/'mediator'/f'{task}.json'
            record = {
                'lease': 'lease', 'sources': [], 'phase': 'interrupted',
                'binding': {'taskId': task, 'roomId': room},
                'result': None, 'runtime_binding': None, 'ack': None,
                'update': {'taskId': task, 'kind': 'failed', 'data': {'code': 'runtime_unavailable'}},
            }

            def probe(commands, args, *, shutdown):
                if '--user=10003:10003' in args:
                    return (b'{"pendingReceipts":0,"pendingConversations":0,"foreignReceipts":0,"foreignConversations":0}'
                            if shutdown else b'{"conversations":0,"receipts":0}')
                script, *scope = args[args.index('-c') + 1:]
                result = subprocess.run([sys.executable, '-c', script.replace('/source', tmp), *scope],
                                        capture_output=True)
                if result.returncode:
                    raise GateError('mediator probe failed')
                return result.stdout

            binding._isolated_probe = probe
            write(path, record)
            with self.assertRaises(GateError):
                binding.check_worker_and_mediator_quiescence(None, shutdown=False)
            binding.check_worker_and_mediator_quiescence(None, shutdown=True, retained_room=room,
                                                         terminal_tasks={task: 'failed'})
            for candidate, state in (
                (record, 'completed'),
                (dict(record, phase='submission-intent'), 'failed'),
                (dict(record, result={'unexpected': 'replayable output'}), 'failed'),
                (dict(record, binding={'taskId': task, 'roomId': 'other'}), 'failed'),
                (dict(record, binding={'taskId': 'other', 'roomId': room}), 'failed'),
            ):
                with self.subTest(candidate=candidate, state=state):
                    write(path, candidate)
                    with self.assertRaises(GateError):
                        binding.check_worker_and_mediator_quiescence(None, shutdown=True, retained_room=room,
                                                                     terminal_tasks={task: state})
            result = {'kind': 'conversation-reply.v1'}
            write(path, dict(record, phase='acknowledged', result=result, runtime_binding={},
                             update={'taskId': task, 'kind': 'completed', 'data': result}, ack={'taskId': task}))
            binding.check_worker_and_mediator_quiescence(None, shutdown=True, retained_room=room,
                                                         terminal_tasks={task: 'completed'})
            with self.assertRaises(GateError):
                binding.check_worker_and_mediator_quiescence(None, shutdown=True, retained_room=room,
                                                             terminal_tasks={})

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
