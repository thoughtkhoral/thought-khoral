import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

from scripts.task9_browser.execution import BoundedCommands, ComposeSnapshot, engine_runtime_limit
from scripts.task9_browser.gates import GateError
from scripts.task9_browser.lifecycle import Deadline


class ExecutionTests(unittest.TestCase):
    def test_kills_command_and_its_children_with_a_single_work_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / 'leaked'
            child = 'import pathlib,sys,time;time.sleep(0.8);pathlib.Path(sys.argv[1]).touch()'
            parent = 'import subprocess,sys,time;subprocess.Popen(sys.argv[1:]);time.sleep(30)'
            command = BoundedCommands(deadline=Deadline(0.8, 0.6))
            with self.assertRaises(TimeoutError):
                command.run([sys.executable, '-c', parent, sys.executable, '-c', child, str(marker)], timeout=5)
            time.sleep(0.85)
            self.assertFalse(marker.exists())

    def test_engine_limit_retains_absolute_expiry_after_start_delay(self):
        deadline = Deadline(3600, 600, lambda: 10)
        seconds, latest_start = engine_runtime_limit(deadline, 40)
        self.assertEqual(latest_start + seconds, deadline.end)
        self.assertEqual(seconds, 3560)

    def test_frozen_compose_allows_only_reviewed_expiry_substitution(self):
        template = {'name': 'project', 'services': {'worker': {'image': 'sha256:' + 'a'*64,
                    'environment': {'THOUGHT_KHORAL_CODEX_ADMISSION_EXPIRES_AT': 'REVIEWED'}}}}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'execution.json'
            snapshot = ComposeSnapshot(template, path, 'worker')
            actual = json.loads(json.dumps(template))
            actual['services']['worker']['environment']['THOUGHT_KHORAL_CODEX_ADMISSION_EXPIRES_AT'] = '2030-01-01T01:00:00Z'
            snapshot.freeze(actual, '2030-01-01T01:00:00Z')
            self.assertEqual(json.loads(path.read_text()), actual)
            snapshot.verify()
            actual['services']['worker']['image'] = 'sha256:' + 'b'*64
            with self.assertRaises(GateError):
                snapshot.freeze(actual, '2030-01-01T01:00:00Z')
            path.write_text(json.dumps(actual))
            with self.assertRaises(GateError):
                snapshot.verify()
