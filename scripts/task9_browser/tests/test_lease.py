import json
from pathlib import Path
import subprocess
import tempfile
import time
import unittest

from scripts.task9_browser.execution import ComposeSnapshot, EXPIRY
from scripts.task9_browser.gates import GateError
from scripts.task9_browser.lease import LEASE_ENV, LEASE_SCRIPT, lease_entrypoint, verify_lease


class LeaseTests(unittest.TestCase):
    def test_late_or_invalid_start_cannot_execute_original_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / 'launched'
            command = lease_entrypoint(['/bin/sh', '-c', 'touch "$1"', 'fixture', str(marker)])
            for value in ('', 'invalid', str(int(time.time()) - 1)):
                with self.subTest(value=value):
                    result = subprocess.run(command, env={LEASE_ENV: value}, capture_output=True, timeout=4)
                    self.assertEqual(result.returncode, 124)
                    self.assertFalse(marker.exists())

    def test_reviewed_snapshot_binds_absolute_expiry_to_every_opt_in(self):
        leased = ('worker', 'mediator')
        services = {name: {'entrypoint': lease_entrypoint(['/bin/true']), 'environment': {LEASE_ENV: '0'}}
                    for name in leased}
        services['worker']['environment'][EXPIRY] = 'REVIEWED'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'compose.json'
            snapshot = ComposeSnapshot({'services': services}, path, 'worker', leased_services=leased)
            active = snapshot.bound_render('2030-01-01T01:00:00Z')
            snapshot.freeze(active, '2030-01-01T01:00:00Z')
            actual = json.loads(path.read_text())
            for name in leased:
                self.assertEqual(actual['services'][name]['environment'][LEASE_ENV], '1893459600')
                self.assertIn(LEASE_SCRIPT.replace('$', '$$'), actual['services'][name]['entrypoint'])
            active['services']['mediator']['environment'][LEASE_ENV] = '1893459900'
            with self.assertRaises(GateError):
                snapshot.freeze(active, '2030-01-01T01:00:00Z')

    def test_inspect_rejects_changed_argv_or_duplicate_lease(self):
        entrypoint = lease_entrypoint(['/bin/true'])
        verify_lease({'Entrypoint': entrypoint, 'Env': [f'{LEASE_ENV}=117']}, entrypoint, 117)
        for actual in ({'Entrypoint': ['/bin/true'], 'Env': [f'{LEASE_ENV}=117']},
                       {'Entrypoint': entrypoint, 'Env': [f'{LEASE_ENV}=117', f'{LEASE_ENV}=999']}):
            with self.assertRaises(GateError):
                verify_lease(actual, entrypoint, 117)
