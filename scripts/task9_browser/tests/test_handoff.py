from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timedelta, timezone
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.task9_browser.execution import write_private
from scripts.task9_browser.lifecycle import Deadline
from scripts.task9_browser.packet_evidence import BrowserEvidence


class BrowserHandoffTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.directory = self.root / 'execution'
        self.directory.mkdir(mode=0o700)
        self.attempt = 'fixture-run'
        self.evidence = BrowserEvidence(self.directory)
        self.expiry = datetime.now(timezone.utc) + timedelta(minutes=1)

    def invoke(self, action, *flags):
        from scripts.task9_browser.handoff import main

        output = StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            code = main([action, str(self.directory), *flags], state_root=self.root)
        return code, output.getvalue()

    def test_rehearsal_runs_both_handoffs_without_leaving_files(self):
        status, output = self.invoke('rehearse')
        self.assertEqual(status, 0, output)
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_completion_requires_the_active_attempt_and_explicit_attestation(self):
        marker = self.directory / 'ready-for-browser.marker'
        write_private(marker, json.dumps({'attempt': self.attempt, 'workEndsAt': self.expiry.isoformat()}).encode())
        wrong = ('--attempt', 'another-run', '--checks-passed')
        valid = ('--attempt', self.attempt, '--checks-passed')
        self.assertNotEqual(self.invoke('complete', *wrong)[0], 0)
        self.assertNotEqual(self.invoke('complete', '--attempt', self.attempt)[0], 0)
        self.assertIsNone(self.evidence.browser_observations(self.attempt))
        self.assertEqual(self.invoke('complete', *valid)[0], 0)
        self.assertEqual(self.evidence.browser_observations(self.attempt)['turnsSubmitted'], 0)
        self.assertNotEqual(self.invoke('complete', *valid)[0], 0)

    def test_recovery_acknowledges_only_a_current_request_and_keeps_the_challenge_private(self):
        valid = ('--attempt', self.attempt, '--actor', 'alice', '--connected')
        request = self.evidence.request_recovery(self.attempt, self.expiry)
        status, output = self.invoke('recovered', *valid)
        self.assertEqual(status, 0, output)
        self.assertNotIn(request['challenge'], output)
        self.assertTrue(self.evidence.check_recovery(request))
        self.assertNotEqual(self.invoke('recovered', *valid)[0], 0)

    def test_expired_requests_never_publish_completion_or_recovery(self):
        past = self.expiry - timedelta(minutes=2)
        marker = self.directory / 'ready-for-browser.marker'
        write_private(marker, json.dumps({'attempt': self.attempt, 'expiresAt': self.expiry.isoformat(),
                                         'workEndsAt': past.isoformat()}).encode())
        self.assertNotEqual(self.invoke('complete', '--attempt', self.attempt, '--checks-passed')[0], 0)
        self.assertFalse((self.directory / 'browser-complete.json').exists())
        marker.unlink()
        self.evidence.request_recovery(self.attempt, past)
        self.assertNotEqual(self.invoke('recovered', '--attempt', self.attempt, '--actor', 'bob', '--connected')[0], 0)
        self.assertFalse((self.directory / 'browser-recovered.json').exists())

    def test_recovery_request_is_invisible_until_its_private_payload_is_complete(self):
        path = self.directory / 'browser-recovery-request.json'
        deadline = Deadline(30, 10)

        def stage(staging_path, contents):
            write_private(staging_path, contents)
            self.assertFalse(path.exists())

        with patch('scripts.task9_browser.execution.write_private', side_effect=stage) as write:
            self.evidence.request_recovery(self.attempt, deadline.expires_utc)

        write.assert_called_once()
        self.assertTrue(path.is_file())

    def test_readiness_revoked_during_staging_prevents_publication(self):
        deadline = Deadline(30, 10)
        self.evidence.mark_ready(self.attempt, deadline)
        marker = self.directory / 'ready-for-browser.marker'

        def revoke_after_staging(staging_path, contents):
            write_private(staging_path, contents)
            marker.unlink()

        with patch('scripts.task9_browser.execution.write_private', side_effect=revoke_after_staging):
            status, _ = self.invoke('complete', '--attempt', self.attempt, '--checks-passed')

        self.assertNotEqual(status, 0)
        self.assertFalse((self.directory / 'browser-complete.json').exists())

    def test_recovery_reader_rejects_acknowledgment_read_after_its_deadline(self):
        now = 0
        deadline = Deadline(30, 10, lambda: now)

        def read_past_deadline(request):
            nonlocal now
            now = 31
            return True

        with patch.object(self.evidence, 'check_recovery', side_effect=read_past_deadline):
            with self.assertRaises(TimeoutError):
                self.evidence.verify_restored_browser(self.attempt, deadline)

    def test_recovery_request_and_reader_share_the_watchdog_cutoff(self):
        now = 0
        deadline = Deadline(30, 10, lambda: now)

        def read_after_watchdog(request):
            nonlocal now
            self.assertEqual(datetime.fromisoformat(request['expiresAt']),
                             deadline.expires_utc - timedelta(seconds=5))
            now = 26
            return True

        with patch.object(self.evidence, 'check_recovery', side_effect=read_after_watchdog):
            with self.assertRaises(TimeoutError):
                self.evidence.verify_restored_browser(self.attempt, deadline, shutdown_reserve=5)
