import json
from pathlib import Path
import tempfile
import unittest

from scripts.task9_browser.gates import GateError, digest
from scripts.task9_browser.packet import validate_authority, read_reviewed_packet


class PacketTests(unittest.TestCase):
    def test_launch_authority_requires_no_provider_or_tool_use(self):
        settings = {'kind':'task9-browser-packet-v3','scope':'provider-isolated-no-turn',
                    'providerCallsApproved':False,'toolProbesApproved':False,'activationApproved':False}
        validate_authority(settings, activate=False)
        with self.assertRaises(GateError):
            validate_authority(settings, activate=True)
        settings['activationApproved'] = True
        validate_authority(settings, activate=True)
        settings['providerCallsApproved'] = True
        with self.assertRaises(GateError):
            validate_authority(settings, activate=True)

    def test_rejects_changes_to_reviewed_packet_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'packet.json'
            raw = b'{"scope":"approved"}'
            path.write_bytes(raw)
            path.chmod(0o600)
            self.assertEqual(read_reviewed_packet(path,digest(raw)),json.loads(raw))
            path.write_bytes(b'{"scope":"changed"}')
            with self.assertRaises(GateError):
                read_reviewed_packet(path,digest(raw))
