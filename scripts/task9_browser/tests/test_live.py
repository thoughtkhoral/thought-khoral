from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from scripts.task9_browser.engine import PodmanSession
from scripts.task9_browser.gates import GateError
from scripts.task9_browser.lifecycle import Deadline, Phase, supervise
from scripts.task9_browser.lease import LEASE_ENV, lease_entrypoint
from scripts.task9_browser.live import LiveAdapter, LiveEvidence, LiveWindow, collect_worker_diagnostics, validate_live_authority, validate_live_project, validate_live_tasks
from scripts.task9_browser.packet import validate_authority
from scripts.task9_browser.packet_evidence import BrowserEvidence
from scripts.task9_browser.routes import validate_routes
from scripts.task9_browser.runtime import FIXTURE_PROJECT
from scripts.task9_browser.tests.test_window import EngineFixture
from scripts.task9_browser.window import BROKER, CODEX_AGENT, OPT_IN, OWNER, POSTGRES, PROTECTED, PROXY, WORKER


ROOM = '41111111-1111-4111-8111-111111111111'
LEO = '42222222-2222-4222-8222-222222222222'
TASK = '43333333-3333-4333-8333-333333333333'


class LiveTests(unittest.TestCase):
    def test_both_humans_must_see_the_exact_reviewed_catalog_and_default(self):
        evidence = object.__new__(LiveEvidence)
        evidence.room = ROOM
        evidence.policy = {
            'catalogRevision': 'reviewed', 'model': 'baseline', 'reasoningEffort': 'effort-medium',
            'models': [{'id': 'baseline', 'reasoningEfforts': ['effort-medium', 'effort-high']},
                       {'id': 'alternate', 'reasoningEfforts': ['effort-low']}],
        }
        profile = 'thought-khoral.agent-conversation.v1'
        catalog = {
            'profileVersion': profile, 'catalogRevision': 'reviewed', 'nextCursor': None,
            'data': [{'id': 'alternate', 'supportedReasoningEfforts': [{'id': 'effort-low'}]},
                     {'id': 'baseline', 'supportedReasoningEfforts': [{'id': 'effort-high'}, {'id': 'effort-medium'}]}],
        }
        defaults = {
            'profileVersion': profile, 'roomId': ROOM, 'agentId': CODEX_AGENT,
            'selectedSettings': {'model': 'baseline', 'reasoningEffort': 'effort-medium',
                                 'catalogRevision': 'reviewed'},
        }
        headers = (200, 'application/json', 'no-store')
        reviewed = ((*headers, catalog), (*headers, defaults))
        evidence.read_catalog_and_defaults = Mock(return_value=reviewed)
        commands = object()
        evidence.verify_catalog(commands)
        self.assertEqual([call.args[0] for call in evidence.read_catalog_and_defaults.call_args_list],
                         ['alice', 'bob'])
        for name, edit in (
            ('missing model', lambda body, _: body['data'].pop(0)),
            ('extra model', lambda body, _: body['data'].append({'id': 'other'})),
            ('duplicate model', lambda body, _: body['data'].append(body['data'][0])),
            ('wrong effort', lambda body, _: body['data'][0]['supportedReasoningEfforts'][0].update(id='effort-high')),
            ('duplicate effort', lambda body, _: body['data'][0]['supportedReasoningEfforts'].append({'id': 'effort-low'})),
            ('pagination', lambda body, _: body.update(nextCursor='next')),
            ('wrong default', lambda _, view: view['selectedSettings'].update(reasoningEffort='effort-high')),
            ('wrong revision', lambda body, view: (body.update(catalogRevision='other'),
                                                 view['selectedSettings'].update(catalogRevision='other'))),
        ):
            with self.subTest(case=name):
                changed_catalog, changed_defaults = deepcopy((catalog, defaults))
                edit(changed_catalog, changed_defaults)
                evidence.read_catalog_and_defaults = Mock(side_effect=[
                    reviewed, ((*headers, changed_catalog), (*headers, changed_defaults)),
                ])
                with self.assertRaises(GateError):
                    evidence.verify_catalog(commands)

    def test_worker_diagnostics_retain_only_bounded_allowlisted_labels(self):
        valid = b'codex-native-failure phase=turn gate=notification_schema method=thread/tokenUsage/updated code=runtime_unavailable'
        unknown = b'codex-native-failure phase=turn gate=unknown_notification method=unknown code=runtime_unavailable'
        payload = b'\n'.join([b'private provider stdout', valid, valid+b' secret',
                              valid.replace(b'thread/tokenUsage/updated', b'private-method'), unknown] * 20)
        self.assertEqual(collect_worker_diagnostics(payload), [
            {'phase': 'turn', 'gate': 'notification_schema', 'method': 'thread/tokenUsage/updated',
             'code': 'runtime_unavailable'},
            {'phase': 'turn', 'gate': 'unknown_notification', 'method': 'unknown', 'code': 'runtime_unavailable'},
        ] * 4)

    def test_recovery_retains_diagnostics_from_only_the_owned_worker(self):
        from json import loads
        captured = {WORKER: 'a'*64}
        owned = {WORKER: {'Id': captured[WORKER]}, PROXY: {'Id': 'b'*64}}
        line = b'codex-native-failure phase=turn gate=receive method=item/completed code=runtime_unavailable'
        with tempfile.TemporaryDirectory() as tmp:
            adapter = object.__new__(LiveAdapter)
            adapter.directory = Path(tmp)
            adapter.run_id = 'run'
            adapter.commands = Mock()
            adapter.commands.run.return_value = SimpleNamespace(stdout=b'synthetic-private-log', stderr=line)
            with patch.object(PodmanSession, 'recovery_inventory', return_value=owned):
                self.assertEqual(adapter.recovery_inventory(captured), owned)
                adapter.commands.run.assert_called_once_with(['podman', 'logs', '--tail=40', captured[WORKER]],
                                                             timeout=2, shutdown=True)
                report = loads((adapter.directory/'worker-diagnostics.private.json').read_text())
                self.assertEqual(report, {'attempt': 'run', 'errors': [
                    {'phase': 'turn', 'gate': 'receive', 'method': 'item/completed', 'code': 'runtime_unavailable'}]})
                adapter.commands.run.side_effect = TimeoutError
                self.assertEqual(adapter.recovery_inventory(captured), owned)

    def test_recovery_handoff_carries_the_live_fixture_room(self):
        with tempfile.TemporaryDirectory() as folder:
            evidence = BrowserEvidence(Path(folder))
            evidence.recovery_room = ROOM
            request = evidence.request_recovery('fixture', datetime(2030, 1, 1, tzinfo=timezone.utc))
            self.assertEqual(request['room'], ROOM)

    def test_live_authority_is_distinct_and_cannot_approve_tool_probes(self):
        packet = dict(kind='task9-live-packet-v1', scope='provider-live-fixture',
                      activationApproved=True, providerCallsApproved=True, toolProbesApproved=False)
        validate_live_authority(packet, activate=True)
        with self.assertRaises(GateError):
            validate_authority(packet, activate=True)
        for key, value in [('toolProbesApproved', True), ('activationApproved', False), ('providerCallsApproved', False)]:
            with self.subTest(key=key), self.assertRaises(GateError):
                validate_live_authority(dict(packet, **{key: value}), activate=True)

    def test_isolated_live_project_rejects_shared_resources(self):
        render = {'name': FIXTURE_PROJECT,
                  'networks': {'fixture': {'name': f'{FIXTURE_PROJECT}_network'}},
                  'services': {BROKER: {'ports': ['127.0.0.1:18080:8080']}, POSTGRES: {}}}
        packet = {'activeRender': render, 'recoveryRender': deepcopy(render),
                  'stateVolume': 'task9-warning-fixture-state',
                  'protectedVolumes': {'postgres': 'task9-warning-fixture-pgdata'}}
        self.assertEqual(validate_live_project(packet), FIXTURE_PROJECT)
        for change in (
            lambda value: value['recoveryRender'].update(name='thought-khoral'),
            lambda value: value.update(stateVolume='shared-state'),
            lambda value: value['protectedVolumes'].update(postgres='thought-khoral-postgres-data'),
            lambda value: value['activeRender']['networks']['fixture'].update(name='thought-khoral-network'),
            lambda value: value['activeRender']['services'][POSTGRES].update(container_name='shared-postgres'),
            lambda value: value['recoveryRender']['services'][BROKER].update(ports=['127.0.0.1:8080:8080']),
        ):
            with self.subTest(change=change), self.assertRaises(GateError):
                other = deepcopy(packet)
                change(other)
                validate_live_project(other)

    def test_only_the_reviewed_provider_default_is_permitted(self):
        route = dict(family=2, type=1, table=254, sourcePrefixLength=0, tos=0,
                     destinationPrefixLength=0, attributes=[{'type':4,'value':'03000000'},
                                                            {'type':5,'value':'0afe0101'}])
        validate_routes([route], {2, 3}, provider_default=(3, '10.254.1.1'))
        with self.assertRaises(ValueError):
            validate_routes([route], {2, 3})
        for routes, spec in [([], (3,'10.254.1.1')), ([route,route], (3,'10.254.1.1')),
                             ([route], (2,'10.254.1.1')), ([route], (3,'10.254.1.2'))]:
            with self.subTest(spec=spec, count=len(routes)), self.assertRaises(ValueError):
                validate_routes(routes, {2, 3}, provider_default=spec)

    def test_live_work_must_match_room_actor_order_and_terminal_state(self):
        first = dict(taskId=TASK, roomId=ROOM, requesterId=LEO, prompt='a'*64, mode='new', state='completed')
        expected = [('a'*64, 'new'), ('b'*64, 'continue'), ('c'*64, 'new')]
        validate_live_tasks([first], ROOM, LEO, expected)
        for change in [{'roomId': LEO}, {'requesterId': ROOM}, {'prompt': 'c'*64}, {'mode': 'continue'}]:
            with self.subTest(change=change), self.assertRaises(GateError):
                validate_live_tasks([dict(first, **change)], ROOM, LEO, expected)
        with self.assertRaises(GateError):
            validate_live_tasks([dict(first, state='running')], ROOM, LEO, expected, terminal=True)
        with self.assertRaises(GateError):
            validate_live_tasks([first,first], ROOM, LEO, expected)

    def test_live_window_recreates_base_on_success_and_failure(self):
        for fail in (False, True):
            with self.subTest(fail=fail):
                fixture = LiveFixture(fail)
                held = {n:fixture.items[n]['Id'] for n in PROTECTED}
                window = LiveWindow(fixture, fixture.inputs, initial=fixture.inputs.recovery,
                                    base_ids={n:fixture.items[n]['Id'] for n in fixture.inputs.recovery})
                result = supervise(window, lambda: Deadline(60, 15))
                self.assertEqual(result.phase, Phase.FAILED if fail else Phase.COMPLETE, result)
                self.assertTrue(window.recovery_verified)
                self.assertTrue(fixture.network_retired)
                self.assertEqual(held, {n:fixture.items[n]['Id'] for n in PROTECTED})
                self.assertTrue(all(name not in fixture.items for name in OPT_IN))
                self.assertLess(fixture.events.index('inspect-isolation'), fixture.events.index(('start',PROXY)))

    def test_wrong_live_route_blocks_proxy_and_deadline_still_restores_base(self):
        for fault in ('route', 'deadline'):
            with self.subTest(fault=fault):
                fixture = LiveFixture(False)
                fixture.fault = fault
                window = LiveWindow(fixture, fixture.inputs, initial=fixture.inputs.recovery,
                                    base_ids={n:fixture.items[n]['Id'] for n in fixture.inputs.recovery})
                result = supervise(window, lambda: Deadline(60, 15))
                self.assertEqual(result.phase, Phase.FAILED, result)
                self.assertTrue(window.recovery_verified)
                self.assertTrue(fixture.network_retired)
                if fault == 'route':
                    self.assertNotIn(('start', PROXY), fixture.events)
                else:
                    self.assertIn('TimeoutError', result.failure)

    def test_restart_requires_the_completed_baseline_and_keeps_exact_id_and_lease(self):
        with tempfile.TemporaryDirectory() as folder:
            adapter = LiveAdapter.__new__(LiveAdapter)
            adapter.directory = Path(folder)
            adapter.run_id = 'fixture-run'
            deadline = SimpleNamespace(expires_utc=datetime(2030,1,1,tzinfo=timezone.utc))
            entry = lease_entrypoint(['/bin/true'])
            before = EngineFixture.make_item(WORKER, 'before-', True, 100)
            before['Config'].update(Entrypoint=entry, Env=[f'{LEASE_ENV}={int(deadline.expires_utc.timestamp())}'])
            after = deepcopy(before)
            after['State']['StartedAt'] = 'after'
            worker_id = before['Id']
            adapter.active = SimpleNamespace(reviewed={'services': {WORKER: {'entrypoint': entry}}})
            adapter.commands = Mock()
            adapter.inspect = Mock(side_effect=[before, after])
            adapter._attempt_owned = Mock()
            adapter.wait_running = Mock()
            adapter.sample_live_tasks = Mock(return_value=[{'state': 'running'}])
            expected = EngineFixture.expected({WORKER: before})
            window = SimpleNamespace(started={WORKER:worker_id, OWNER:'owner'}, inputs=SimpleNamespace(active=expected),
                                     engine_limits={WORKER:100}, runtime_baseline={WORKER:(worker_id,'before-',())},
                                     _isolation=Mock(return_value='rules'), isolation_baseline='rules', sample=Mock())
            with self.assertRaises(GateError):
                adapter.restart_worker(window, deadline)
            adapter.commands.run.assert_not_called()
            adapter.sample_live_tasks.return_value = [{'state': 'completed'}]
            adapter.restart_worker(window, deadline)
            adapter.commands.run.assert_called_once_with(['podman','restart','--time','2',worker_id],timeout=20)
            self.assertEqual(window.runtime_baseline[WORKER][:2], (worker_id, 'after'))
            self.assertEqual(adapter.restart, {'startedBefore':'before-', 'startedAfter':'after'})


class LiveFixture(EngineFixture):
    network_retired = False
    provider_network = 'second'

    def __init__(self, fail):
        super().__init__()
        self.fail = fail

    def inspect_isolation(self, identifier):
        sample, entries, dns, rules = super().inspect_isolation(identifier)
        entries['second'].update(internal=False, gateway='10.200.2.1', bridgeGateway='10.200.2.1')
        sample['addresses'].append({'index':3,'prefix':24,'attributes':[{'type':1,'value':'0ac80202'}]})
        sample['routesAllTables'] = [dict(family=2,type=1,table=254,sourcePrefixLength=0,tos=0,
                                         destinationPrefixLength=0,attributes=[{'type':4,'value':'03000000'},
                                                                              {'type':5,'value':'0ac80201'}])]
        if self.fault == 'route':
            sample['routesAllTables'][0]['attributes'][1]['value'] = '0ac80209'
        return sample, entries, dns, rules

    def sample_live_tasks(self, ready):
        if self.fail and ready:
            raise GateError('unexpected fixture task')

    def observe_live(self, window, deadline):
        if self.fault == 'deadline':
            raise TimeoutError('simulated live work cutoff')
        window.sample(deadline)
        return {'live': 'fixture'}

    def remove_live_network(self):
        self.network_retired = True

    def check_live_recovery(self):
        self.events.append('live-recovery')
