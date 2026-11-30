import json
from pathlib import Path
import tempfile
import unittest

from scripts.task9_browser.gates import GateError
from scripts.task9_browser.packet_evidence import BrowserEvidence, read_private_json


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
            request = evidence.request_recovery('r1')
            report = dict(request, connected=True, actor='bob')
            write(Path(tmp)/'browser-recovered.json', report)
            self.assertTrue(evidence.check_recovery(request))
            report['challenge']='wrong'
            write(Path(tmp)/'browser-recovered.json', report)
            with self.assertRaises(GateError):
                evidence.check_recovery(request)
