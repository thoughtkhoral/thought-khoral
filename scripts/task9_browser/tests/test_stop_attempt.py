import json
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch

from scripts.task9_browser import stop_attempt
from scripts.task9_browser.engine import RUN_LABEL, container_name
from scripts.task9_browser.window import WORKER


class StopAttemptTests(unittest.TestCase):
    def test_watchdog_stops_opt_ins_when_readiness_marker_cleanup_fails(self):
        with TemporaryDirectory() as tmp:
            marker = Path(tmp)/'ready-for-browser.marker'
            marker.mkdir()  # Unlink fails even when the owner can write the directory.
            items = [(WORKER, 'a'*64, 'running')]
            with patch.object(stop_attempt, '_owned_inventory', side_effect=[(items,False),([],False)]), \
                    patch.object(stop_attempt, '_stop', return_value=True) as stop:
                self.assertEqual(stop_attempt.main('run', tmp, time.monotonic()+10), 1)
            self.assertEqual(stop.call_args.args[0], 'a'*64)
            receipt = json.loads((Path(tmp)/'watchdog.private.json').read_text())
            self.assertTrue(receipt['optInsStopped'])
            self.assertFalse(receipt['readinessRevoked'])

    def test_renamed_run_owned_worker_is_stopped_but_receipt_is_unverified(self):
        with TemporaryDirectory() as tmp:
            item = {'Id':'a'*64, 'Names':[container_name(WORKER)+'-renamed'], 'State':'running',
                    'Labels':{RUN_LABEL:'run','com.docker.compose.project':'thought-khoral',
                              'com.docker.compose.service':WORKER}}
            from subprocess import CompletedProcess
            def fake_engine(args, **_):
                if args[1]=='stop':
                    self.assertEqual(args[-1], item['Id'])
                    item['State']='exited'
                    return CompletedProcess(args,0,b'',b'')
                return CompletedProcess(args,0,json.dumps([item]).encode(),b'')
            with patch.object(stop_attempt.subprocess,'run',side_effect=fake_engine):
                self.assertEqual(stop_attempt.main('run', tmp, time.monotonic()+10), 1)
            self.assertEqual(item['State'],'exited')
            receipt = json.loads((Path(tmp)/'watchdog.private.json').read_text())
            self.assertFalse(receipt['optInsStopped'])

    def test_isolated_watchdog_scopes_matching_run_label_to_its_project(self):
        project = 'thought-khoral-task9-fixture'
        def item(compose_project, identifier):
            return {'Id': identifier, 'Names': [container_name(WORKER, compose_project)], 'State': 'running',
                    'Labels': {RUN_LABEL: 'run', 'com.docker.compose.project': compose_project,
                               'com.docker.compose.service': WORKER}}
        rows = [item('thought-khoral', 'a'*64), item(project, 'b'*64)]
        with patch.object(stop_attempt.subprocess, 'run') as run:
            run.return_value.stdout = json.dumps(rows).encode()
            owned, malformed = stop_attempt._owned_inventory('run', 1, project)
        self.assertFalse(malformed)
        self.assertEqual(owned, [(WORKER, 'b'*64, 'running')])
