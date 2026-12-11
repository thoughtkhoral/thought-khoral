import hashlib
import json
import struct
import tempfile
import unittest
from pathlib import Path

from scripts.task9_browser.gates import (
    FrozenInputs, GateError, catalog_ready, check_services, remove_owned,
    validate_firewall,
)
from scripts.task9_browser.routes import decode_dump, validate_routes, validate_rules


def inspect(name, **state):
    config = {} if name == 'mediator' else {'Healthcheck': {'Test': ['CMD', 'health']}}
    return {'Name': name, 'Id': name + '-id', 'Image': name + '-image', 'Mounts': [],
            'Config': config, 'State': {'Running': True, 'StartedAt': 'test', **state}}


class GateTests(unittest.TestCase):
    def test_healthless_mediator_requires_authenticated_application_evidence(self):
        inventory = {'mediator': inspect('mediator'), 'worker': inspect('worker', Health={'Status': 'healthy'})}
        check_services(inventory, {'mediator': False, 'worker': True})
        inventory['worker']['State']['Health']['Status'] = 'unhealthy'
        with self.assertRaises(GateError):
            check_services(inventory, {'mediator': False, 'worker': True})
        data = {'data': [{'id': 'model', 'supportedReasoningEfforts': [{'id': 'effort-medium'}]}], 'catalogRevision': 'r1'}
        defaults = {'selectedSettings': {'model': 'model', 'reasoningEffort': 'effort-medium', 'catalogRevision': 'r1'}}
        good = (200, 'application/json', 'no-store')
        admitted = {'model': {'effort-medium'}}
        catalog_ready((*good, data), (*good, defaults), admitted, 'model', 'effort-medium')
        with self.assertRaises(GateError):
            catalog_ready((401, *good[1:], data), (*good, defaults), admitted, 'model', 'effort-medium')
        with self.assertRaises(GateError):
            catalog_ready((*good, data), (*good, defaults), admitted, 'model', 'effort-low')

    def test_cleanup_removes_stopped_dependents_before_owner_and_continues_on_error(self):
        present = dict.fromkeys(['owner-id', 'mediator-id', 'other-id'])
        def remove(identifier):
            if identifier == 'other-id':
                raise RuntimeError('engine failure')
            if identifier == 'owner-id' and 'mediator-id' in present:
                raise RuntimeError('dependent')
            del present[identifier]
        result = remove_owned({'owner': set(), 'mediator': {'owner'}, 'other': set()},
                              {n: inspect(n, Running=False) for n in ['owner', 'mediator', 'other']},
                              lambda _: None, remove)
        self.assertEqual(set(result), {'other'})
        self.assertEqual(set(present), {'other-id'})

    def test_firewall_requires_complete_ordered_policy(self):
        approved = '-P INPUT ACCEPT\n-P FORWARD ACCEPT\n-P OUTPUT ACCEPT\n-N THOUGHT_CODEX_EGRESS\n-A OUTPUT -j THOUGHT_CODEX_EGRESS\n-A THOUGHT_CODEX_EGRESS -j REJECT --reject-with icmp-port-unreachable\n'
        fingerprint = hashlib.sha256(approved.encode()).hexdigest()
        validate_firewall(approved, fingerprint)
        for extra in ['-A OUTPUT -j ACCEPT', '-A OUTPUT -j OTHER', '-A FORWARD -j ACCEPT']:
            changed = approved.replace('-A OUTPUT -j THOUGHT_CODEX_EGRESS', extra + '\n-A OUTPUT -j THOUGHT_CODEX_EGRESS')
            with self.subTest(extra=extra), self.assertRaises(GateError):
                validate_firewall(changed, fingerprint)
        changed = approved.replace('-A OUTPUT -j THOUGHT_CODEX_EGRESS', '-A OUTPUT -j ACCEPT\n-A OUTPUT -j THOUGHT_CODEX_EGRESS')
        with self.assertRaises(GateError):
            validate_firewall(changed, hashlib.sha256(changed.encode()).hexdigest())

    def test_frozen_input_rejects_edits_before_dispatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'compose.json'
            path.write_text('{"services":{}}')
            frozen = FrozenInputs.capture([path])
            frozen.verify()
            path.write_text('{"services":{"unexpected":{}}}')
            with self.assertRaises(GateError):
                frozen.verify()


class RouteTests(unittest.TestCase):
    @staticmethod
    def message(kind, flags=0, body=b'', seq=1):
        return struct.pack('=IHHII', 16 + len(body), kind, flags, seq, 0) + body

    def test_dump_fails_closed_on_interrupted_error_truncated_and_wrong_sender(self):
        done = self.message(3, body=bytes(4))
        self.assertEqual(decode_dump([(done, 0, (0, 0))]), [])
        for packet in [(self.message(3, 16, bytes(4)), 0, (0, 0)),
                       (self.message(3, body=struct.pack('=i', -4)), 0, (0, 0)),
                       (self.message(4), 0, (0, 0)),
                       (done[:-1], 0, (0, 0)), (done, 32, (0, 0)),
                       (done, 0, (10, 0)), (self.message(3, body=bytes(4), seq=2), 0, (0, 0))]:
            with self.subTest(packet=packet), self.assertRaises(ValueError):
                decode_dump([packet])

    def test_indirect_routes_and_unapproved_policy_rules_are_rejected(self):
        for attr in [5, 9, 18, 21, 22, 30]:
            with self.subTest(attr=attr), self.assertRaises(ValueError):
                validate_routes([{'family': 2, 'table': 254, 'type': 1, 'destinationPrefixLength': 24,
                                  'sourcePrefixLength': 0, 'tos': 0,
                                  'attributes': [{'type': attr, 'value': '00000000'}]}], {1, 2})
        with self.assertRaises(ValueError):
            validate_rules([{'header': struct.pack('=BBBBBBBBI', 2, 24, 0, 0, 254, 0, 0, 1, 0).hex(), 'attributes': []}])
