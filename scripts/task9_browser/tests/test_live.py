from copy import deepcopy
from datetime import datetime, timezone
import json
from hashlib import sha256
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from scripts.task9_browser.engine import PodmanSession
from scripts.task9_browser.gates import GateError, digest
from scripts.task9_browser.lifecycle import Deadline, Phase, supervise
from scripts.task9_browser.lease import LEASE_ENV, lease_entrypoint
from scripts.task9_browser.live import (ACTORS, PROFILE, RUNNER_FINISHED, LiveAdapter, LiveEvidence, LiveWindow,
    ALTERNATE, TURN_CASES, collect_worker_diagnostics, handoff, validate_live_authority, validate_live_project,
    validate_live_tasks)
from scripts.task9_browser.packet import validate_authority
from scripts.task9_browser.packet_evidence import READY_MARKER
from scripts.task9_browser.routes import validate_routes
from scripts.task9_browser.runtime import BASE_PROJECT, FIXTURE_PROJECT
from scripts.task9_browser.tests.test_window import EngineFixture
from scripts.task9_browser.window import BROKER, CODEX_AGENT, OPT_IN, OWNER, POSTGRES, PROTECTED, PROXY, WORKER


ROOM = '41111111-1111-4111-8111-111111111111'
LEO = '42222222-2222-4222-8222-222222222222'
TASK = '43333333-3333-4333-8333-333333333333'


class LiveTests(unittest.TestCase):
    def test_broker_origin_and_published_port_are_fixed_in_both_projects(self):
        for project, port in ((BASE_PROJECT, 8080), (FIXTURE_PROJECT, 18080)):
            with self.subTest(project=project):
                render = {'name': project, 'networks': {},
                          'services': {BROKER: {'ports': [f'127.0.0.1:{port}:8080']}}}
                packet = {'activeRender': render, 'recoveryRender': deepcopy(render),
                          'stateVolume': 'task9-warning-fixture-state', 'protectedVolumes': {}}
                self.assertEqual(validate_live_project(packet, f'http://127.0.0.1:{port}'), project)
                for origin in (f'http://localhost:{port}', 'http://127.0.0.1:18000', f'http://127.0.0.1:{port}/'):
                    with self.assertRaises(GateError):
                        validate_live_project(packet, origin)
                packet['activeRender']['services'][BROKER]['ports'] = [f'127.0.0.2:{port}:8080']
                with self.assertRaises(GateError):
                    validate_live_project(packet, f'http://127.0.0.1:{port}')

    def test_live_handoffs_carry_the_activated_packet_digest(self):
        with tempfile.TemporaryDirectory() as home:
            home = Path(home).resolve()
            directory = home/'.local/state/thoughtkhoral/task9/live'
            directory.mkdir(parents=True, mode=0o700)
            directory.parent.chmod(0o700)
            raw = {'kind':'task9-live-packet-v1', 'scope':'provider-live-fixture', 'activationApproved':True,
                   'providerCallsApproved':True, 'toolProbesApproved':False, 'runId':'same-attempt',
                   'runDirectory':str(directory)}
            packet = directory.parent/'packet.json'
            packet.write_text(json.dumps(raw))
            packet.chmod(0o600)
            approval = digest(packet.read_bytes())
            evidence = object.__new__(LiveEvidence)
            evidence.directory = directory
            evidence.packet_sha256 = 'f'*64
            evidence.mark_ready(raw['runId'], Deadline(30, 10))
            with patch('pathlib.Path.home', return_value=Path(home)):
                with self.assertRaises(GateError):
                    handoff(['runner-finished', str(packet), '--sha256', approval])
                self.assertFalse((directory/RUNNER_FINISHED).exists())
                (directory/READY_MARKER).unlink()
                evidence.packet_sha256 = approval
                evidence.mark_ready(raw['runId'], Deadline(30, 10))
                self.assertEqual(handoff(['runner-finished', str(packet), '--sha256', approval]), 0)
            self.assertEqual(json.loads((directory/RUNNER_FINISHED).read_text()),
                             {'attempt':raw['runId'], 'packetSha256':approval})

    def test_live_recovery_requires_the_supervisor_packet_and_a_fresh_browser_connection(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder).resolve()
            directory = home/'.local/state/thoughtkhoral/task9/live'
            directory.mkdir(parents=True, mode=0o700)
            directory.parent.chmod(0o700)
            operator = directory.parent/'operator.json'
            operator.write_text(json.dumps({'roomId':ROOM}))
            operator.chmod(0o600)
            raw = {'kind':'task9-live-packet-v1', 'scope':'provider-live-fixture', 'activationApproved':True,
                   'providerCallsApproved':True, 'toolProbesApproved':False, 'runId':'same-attempt',
                   'runDirectory':str(directory), 'liveOperatorPacket':str(operator),
                   'fileSha256':{str(operator):digest(operator.read_bytes())}}
            packet = directory.parent/'packet.json'
            packet.write_text(json.dumps(raw))
            packet.chmod(0o600)
            approval = digest(packet.read_bytes())
            evidence = object.__new__(LiveEvidence)
            evidence.directory = directory
            evidence.recovery_room = ROOM
            evidence.packet_sha256 = approval
            deadline = Deadline(30, 10)
            request = evidence.request_recovery(raw['runId'], deadline.expires_utc)
            args = ['browser-recovered', str(packet), '--sha256', approval, '--actor', 'bob']
            with patch('pathlib.Path.home', return_value=home):
                with self.assertRaises(GateError):
                    handoff(args)
                evidence.mark_ready(raw['runId'], deadline)
                with self.assertRaises(GateError):
                    handoff([*args, '--connected'])
                (directory/READY_MARKER).unlink()
                self.assertEqual(handoff([*args, '--connected']), 0)
            self.assertTrue(evidence.check_recovery(request))

    def test_provider_bridge_membership_requires_only_the_captured_owner(self):
        adapter = object.__new__(LiveAdapter)
        adapter.run_id = 'run'
        adapter.network_names = {'fresh':'provider'}
        owner = 'a'*64
        bridge = {'name':'provider', 'id':'b'*64, 'internal':False, 'driver':'bridge',
                  'labels':{'org.thoughtkhoral.task9-browser-run':'run'}, 'containers':{owner:{}}}
        adapter._network = Mock(return_value=bridge)
        attachments = {'provider': {'id':bridge['id']}}
        with patch('scripts.task9_browser.adapter.LocalAdapter.inspect_isolation',
                   return_value=({}, attachments, [], {})):
            adapter.inspect_isolation(owner)
            for invalid in ({}, {owner[:12]:{}}, {'c'*64:{}}, {owner:{}, 'c'*64:{}}):
                with self.subTest(invalid=invalid), self.assertRaises(GateError):
                    bridge['containers'] = invalid
                    adapter.inspect_isolation(owner)

    def test_worker_and_proxy_must_join_the_captured_owner_namespaces(self):
        adapter = object.__new__(LiveAdapter)
        owner = 'a'*64
        expected = {name: {'networkMode':f'attempt:{OWNER}', 'pidMode':f'attempt:{OWNER}'}
                    for name in (WORKER, PROXY)}
        bindings = adapter.resolve_runtime(expected, {OWNER:owner})
        self.assertEqual(set(bindings[WORKER].values()) | set(bindings[PROXY].values()), {'container:'+owner})
        for name in (WORKER, PROXY):
            for field in ('networkMode', 'pidMode'):
                with self.subTest(name=name, field=field), self.assertRaises(GateError):
                    updated = deepcopy(expected)
                    updated[name][field] = 'container:'+owner
                    adapter.resolve_runtime(updated, {OWNER:owner})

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

    def test_recovery_handoff_carries_the_live_fixture_room_and_packet_digest(self):
        with tempfile.TemporaryDirectory() as folder:
            evidence = object.__new__(LiveEvidence)
            evidence.directory = Path(folder)
            evidence.recovery_room = ROOM
            evidence.packet_sha256 = 'a'*64
            request = evidence.request_recovery('fixture', datetime(2030, 1, 1, tzinfo=timezone.utc))
            self.assertEqual(request['room'], ROOM)
            self.assertEqual(request['packetSha256'], evidence.packet_sha256)

    def test_live_authority_is_distinct_and_cannot_approve_tool_probes(self):
        packet = dict(kind='task9-live-packet-v1', scope='provider-live-fixture',
                      activationApproved=True, providerCallsApproved=True, toolProbesApproved=False)
        validate_live_authority(packet, activate=True)
        with self.assertRaises(GateError):
            validate_authority(packet, activate=True)
        for key, value in [('toolProbesApproved', True), ('activationApproved', False), ('providerCallsApproved', False)]:
            with self.subTest(key=key), self.assertRaises(GateError):
                validate_live_authority(dict(packet, **{key: value}), activate=True)

    def test_active_broker_fixture_scope_matches_every_reviewed_turn(self):
        default = {'model': 'baseline', 'reasoningEffort': 'effort-medium'}
        alternate = {'model': 'alternate', 'reasoningEffort': 'effort-high'}
        environment_key = 'THOUGHT_KHORAL_CODEX_POLICY_JSON'
        cases = (*TURN_CASES[:2], ALTERNATE, TURN_CASES[-1])
        turns = [{**(alternate if label == ALTERNATE[0] else default), 'mode':mode,
                  'promptSha256':sha256(('@codex-agent '+prompt).encode()).hexdigest()}
                 for label, mode, prompt in cases]
        scope = {'roomId':ROOM, 'requesterId':ACTORS['leo'], 'turns':turns}

        def build(active, recovery, alternate):
            active_render = {'services':{BROKER:{'environment':{environment_key:json.dumps(active)}}}}
            recovery_render = {'services':{BROKER:{'environment':{environment_key:json.dumps(recovery)}}}}
            return LiveEvidence(operator={'roomId':ROOM, 'alternateSettings':alternate}, operator_path=None,
                                runner_source=None, packet_sha256='a'*64, directory='/unused', platform='/pinned',
                                sources={Path('/pinned'):'a'*40}, pg_id='a'*64, probe_image='sha256:'+'a'*64,
                                state_volume='fixture-state', active_snapshot=SimpleNamespace(reviewed=active_render),
                                recovery_render=recovery_render, fixture_passwords={})

        active = {**default, 'fixtureScope':scope}
        self.assertEqual(build(active, default, alternate).cases, cases)
        self.assertEqual(build({**active, 'fixtureScope':{**scope, 'turns':turns[:2]+turns[-1:]}}, default, None).cases,
                         TURN_CASES)
        for policy, restore, requested in ((default, default, alternate), (active, active, alternate),
                                           (active, default, default), (active, default, None),
                                           ({**active, 'fixtureScope':{**scope, 'requesterId':ROOM}}, default, alternate),
                                           ({**active, 'fixtureScope':{**scope, 'turns':list(reversed(turns))}}, default, alternate)):
            with self.subTest(policy=policy, restore=restore, requested=requested), self.assertRaises(GateError):
                build(policy, restore, requested)

    def test_isolated_live_project_rejects_shared_resources(self):
        render = {'name': FIXTURE_PROJECT,
                  'networks': {'fixture': {'name': f'{FIXTURE_PROJECT}_network'}},
                  'services': {BROKER: {'ports': ['127.0.0.1:18080:8080']}, POSTGRES: {}}}
        packet = {'activeRender': render, 'recoveryRender': deepcopy(render),
                  'stateVolume': 'task9-warning-fixture-state',
                  'protectedVolumes': {'postgres': 'task9-warning-fixture-pgdata'}}
        self.assertEqual(validate_live_project(packet, 'http://127.0.0.1:18080'), FIXTURE_PROJECT)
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
                validate_live_project(other, 'http://127.0.0.1:18080')

    def test_runner_evidence_must_match_all_safe_persisted_fields(self):
        evidence = object.__new__(LiveEvidence)
        evidence.room = ROOM
        evidence.cases = [('baseline', 'new', 'fixture')]
        evidence.verify_fixture_messages = Mock()
        evidence.operator = {'evidenceFile': '/ignored', 'workerImageDigest': 'sha256:'+'a'*64,
                             'brokerImageDigest': 'sha256:'+'b'*64,
                             'revisions': {'platform':'b'*40}}
        restart = {'startedBefore':'before', 'startedAfter':'after'}
        task = {'taskId': TASK, 'state': 'completed', 'conversationId': ROOM, 'replyEventId': LEO,
                'selectedSettings': {'model':'model', 'reasoningEffort':'effort-medium'},
                'effectiveSettings': {'model':'model', 'reasoningEffort':'effort-medium'},
                'usage': {'freshness':'unavailable'}}
        check = {**task, 'label':'baseline', 'expectedCodesPresent':True, 'targetedCanaryAbsentFromReply':True}
        result = {'gate':'passed', 'roomId': ROOM, 'evidenceClass':'live-provider-operator-assisted',
                  'acceptanceProfile': {'id':PROFILE}, 'workerImageDigest':evidence.operator['workerImageDigest'],
                  'brokerImageDigest':evidence.operator['brokerImageDigest'],
                  'revisions':evidence.operator['revisions'], 'workerRestart':restart, 'checks':[check]}
        with patch('scripts.task9_browser.live.read_private_json', return_value=result):
            self.assertEqual(evidence.runner_result(None, [task], restart)['runnerCases'], ['baseline'])
            with patch.dict(result, {'brokerImageDigest': 'sha256:'+'c'*64}), self.assertRaises(GateError):
                evidence.runner_result(None, [task], restart)
            for field in ('conversationId', 'replyEventId', 'selectedSettings', 'effectiveSettings', 'usage'):
                with self.subTest(field=field), patch.dict(check, {field:None}), self.assertRaises(GateError):
                    evidence.runner_result(None, [task], restart)

    def test_fixture_replay_must_match_persisted_room_delivery_actor_and_order(self):
        evidence = object.__new__(LiveEvidence)
        evidence.room = ROOM
        events = [
            {'eventId': '00000000-0000-4000-8000-000000000001', 'actorId': ACTORS['maya'],
             'sequence':1, 'delivery':'room', 'audienceIds':[]},
            {'eventId': '00000000-0000-4000-8000-000000000002', 'actorId': ACTORS['leo'],
             'sequence':2, 'delivery':'room', 'audienceIds':[]},
            {'eventId': '00000000-0000-4000-8000-000000000003', 'actorId': ACTORS['leo'],
             'sequence':3, 'delivery':'mentioned', 'audienceIds':[ACTORS['leo'], ACTORS['maya']]},
            {'eventId': '00000000-0000-4000-8000-000000000004', 'actorId': ACTORS['maya'],
             'sequence':6, 'delivery':'room', 'audienceIds':[]},
        ]
        labels = ('maya-fact', 'leo-correction', 'leo-targeted-canary', 'maya-intervening')
        checks = [{**event, 'label':label} for event, label in zip(events, labels)]
        tasks = [{'triggerSequence':4, 'replySequence':5}, {'triggerSequence':7}]
        evidence.read_database = Mock(return_value=json.dumps(events))
        evidence.verify_fixture_messages(None, checks, tasks)
        query = evidence.read_database.call_args.args[1]
        self.assertIn(f"room_id = '{ROOM}'::uuid", query)
        self.assertIn("actor_role = 'human'", query)
        self.assertNotIn("payload->>'text'", query)
        for field, value in (('actorId', ACTORS['maya']), ('audienceIds', [ACTORS['leo'], CODEX_AGENT]),
                             ('delivery', 'room'), ('sequence', 4), ('label', 'maya-fact')):
            with self.subTest(field=field), patch.dict(checks[2], {field:value}), self.assertRaises(GateError):
                evidence.verify_fixture_messages(None, checks, tasks)
        with self.assertRaises(GateError):
            evidence.verify_fixture_messages(None, checks, [dict(tasks[0], replySequence=6), tasks[1]])

    def test_finish_handoff_waits_for_the_acknowledgements_under_the_existing_budget(self):
        for ready in (True, False):
            with self.subTest(ready=ready), tempfile.TemporaryDirectory() as folder:
                adapter = object.__new__(LiveAdapter)
                adapter.directory = Path(folder)
                adapter.run_id = 'run'
                adapter.commands = Mock()
                adapter.restart = {'startedBefore':'before', 'startedAfter':'after'}
                adapter.evidence = Mock()
                identity = {'attempt':'run', 'packetSha256':'a'*64}
                adapter.evidence.attempt_identity.return_value = identity
                (adapter.directory/RUNNER_FINISHED).write_text(json.dumps(identity))
                (adapter.directory/RUNNER_FINISHED).chmod(0o600)
                adapter.sample_live_tasks = Mock(return_value=[{'taskId':TASK}])
                adapter.evidence.final_acknowledgements = Mock(side_effect=[False, ready])
                window = Mock()
                clock = [0.0]
                deadline = Deadline(30, 10, clock=lambda: clock[0])

                def advance(seconds):
                    clock[0] += 5 if ready or clock[0] == 0 else 15

                with patch('scripts.task9_browser.live.time.sleep', side_effect=advance):
                    if ready:
                        self.assertIs(adapter.observe_live(window, deadline), adapter.evidence.runner_result.return_value)
                    else:
                        with self.assertRaises(TimeoutError):
                            adapter.observe_live(window, deadline)
                self.assertEqual(adapter.evidence.final_acknowledgements.call_count, 2)
                self.assertEqual(window.sample.call_count, 2)

    def test_final_settlement_requires_matching_mediator_and_worker_acknowledgements(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            (folder/'mediator').mkdir()
            (folder/'receipts').mkdir()
            evidence = object.__new__(LiveEvidence)
            evidence.room = ROOM
            evidence.state_volume = 'fixture'
            evidence.probe_image = 'image'

            def isolated_probe(commands, args, *, shutdown):
                self.assertFalse(shutdown)
                self.assertTrue(any(arg.endswith('destination=/source,readonly') for arg in args))
                script, *scope = args[args.index('-c') + 1:]
                result = subprocess.run([sys.executable, '-c', script.replace('/source', str(folder)), *scope],
                                        capture_output=True)
                if result.returncode:
                    raise GateError('local fixture probe failed')
                return result.stdout

            evidence._isolated_probe = isolated_probe
            task = {'taskId':TASK, 'conversationId':ROOM, 'replyEventId':LEO}
            ack = {**task, 'textDigest':'a'*64}
            tasks = [{**task, 'acknowledgement':ack}]
            result = {'type':'conversation-reply.v1'}
            record = {'phase':'acknowledged', 'binding':{'taskId':TASK, 'roomId':ROOM}, 'result':result,
                      'runtime_binding':{}, 'ack':ack, 'update':{'taskId':TASK, 'kind':'completed', 'data':result}}
            path = folder/'mediator'/f'{TASK}.json'
            db = sqlite3.connect(folder/'receipts'/'worker.sqlite')
            self.addCleanup(db.close)
            db.executescript('CREATE TABLE receipts (task_id, room_id, phase, ack); '
                             'CREATE TABLE conversations (room_id, state);')
            db.execute('INSERT INTO receipts VALUES (?, ?, ?, NULL)', (TASK, ROOM, 'completed'))
            db.execute('INSERT INTO conversations VALUES (?, ?)', (ROOM, 'ready'))
            db.commit()
            self.assertFalse(evidence.final_acknowledgements(None, tasks))
            path.write_text(json.dumps(record))
            self.assertFalse(evidence.final_acknowledgements(None, tasks))
            db.execute('UPDATE receipts SET ack = ?', (json.dumps(ack),))
            db.commit()
            self.assertTrue(evidence.final_acknowledgements(None, tasks))
            tmp = path.with_suffix('.tmp')
            tmp.write_text('pending save')
            self.assertFalse(evidence.final_acknowledgements(None, tasks))
            tmp.unlink()
            path.write_text(json.dumps({**record, 'ack':{**ack, 'textDigest':'b'*64}}))
            with self.assertRaises(GateError):
                evidence.final_acknowledgements(None, tasks)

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
            adapter.evidence = Mock()
            adapter.evidence.attempt_identity.return_value = {'attempt':'fixture-run', 'packetSha256':'a'*64}
            adapter.inspect = Mock(side_effect=[before, after])
            adapter._attempt_owned = Mock()
            adapter.wait_running = Mock()
            adapter.sample_live_tasks = Mock(return_value=[{'state': 'running'}])
            expected = EngineFixture.expected({WORKER: before})
            expected[WORKER].update(networkMode=f'attempt:{OWNER}', pidMode=f'attempt:{OWNER}')
            for item in (before, after):
                item['HostConfig'].update(NetworkMode='container:owner', PidMode='container:owner')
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
