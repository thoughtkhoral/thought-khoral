"""Supervise a reviewed live-only fixture using the existing bounded lifecycle."""
import argparse
from datetime import datetime, timezone
from functools import partial
from hashlib import sha256
from ipaddress import IPv4Network, ip_network
import json
from pathlib import Path
import re
import sys
import time

from .adapter import LocalAdapter, PROVIDER_NETWORK
from .engine import RUN_LABEL, container_name
from .execution import publish_private
from .gates import catalog_ready, require
from .handoff import private_directory, recovered
from .lease import verify_lease
from .packet import build_window, read_reviewed_packet, run_packet
from .packet_evidence import MEDIATOR_CHECK, READY_MARKER, WORKER_CHECK, PacketEvidence, read_private_json
from .runtime import BASE_PROJECT, FIXTURE_PROJECT, verify_bindings, verify_namespace
from .window import BASE, BROKER, CODEX_AGENT, KEYCLOAK, OWNER, POSTGRES, PROXY, UI, WORKER, BrowserWindow

PROFILE = 'packaged-v1.1-runtime-compat'
RESTART_REQUEST = 'restart-worker.request.json'
RESTART_RECEIPT = 'restart-worker.receipt.json'
RUNNER_FINISHED = 'live-runner.finished.json'
FIXTURE_PORTS = {BROKER: 18080, KEYCLOAK: 18081, UI: 18082}
TASK_RESULT_FIELDS = ('taskId', 'conversationId', 'replyEventId', 'selectedSettings', 'effectiveSettings', 'usage')
UUID = re.compile(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}')
ACTORS = {'maya':'41111111-1111-4111-8111-111111111111', 'leo':'42222222-2222-4222-8222-222222222222'}
FIXTURE_MESSAGES = (('maya-fact', 'maya', 'room'), ('leo-correction', 'leo', 'room'),
                    ('leo-targeted-canary', 'leo', 'mentioned'), ('maya-intervening', 'maya', 'room'))
# Matches the pinned operator runner's individual submissions, in transcript order.
TURN_CASES = (
    ('baseline', 'new', 'Repeat the exact codes from the first two public human messages in this room.'),
    ('continuation-after-restart', 'continue', 'Repeat the exact intervening public code.'),
    ('new-session-baseline', 'new', 'Repeat the exact code from the first public human message in this room.'),
)
ALTERNATE = ('alternate-settings', 'continue', 'Repeat the latest public code.')
TASK_SQL = """BEGIN READ ONLY;
SELECT coalesce(json_agg(row_to_json(t)), '[]') FROM (
  SELECT c.task_id AS "taskId", c.room_id AS "roomId", c.requester_id AS "requesterId", c.state,
         c.conversation_id AS "conversationId", c.reply_event_id AS "replyEventId",
         e.sequence AS "triggerSequence", reply.sequence AS "replySequence",
         c.selected_settings AS "selectedSettings", c.effective_settings AS "effectiveSettings", c.usage,
         c.receipt_acknowledgement AS acknowledgement,
         c.frozen_input#>>'{conversation,mode}' AS mode,
         encode(sha256(convert_to(e.payload->>'text','UTF8')),'hex') AS prompt
  FROM conversation_tasks c
  JOIN room_events e ON e.event_id=c.trigger_event_id AND e.room_id=c.room_id
  LEFT JOIN room_events reply ON reply.event_id=c.reply_event_id AND reply.room_id=c.room_id
  ORDER BY e.sequence, c.task_id LIMIT 5
) t;
COMMIT;"""
FIXTURE_MESSAGE_SQL = """BEGIN READ ONLY;
SELECT coalesce(json_agg(row_to_json(t)), '[]') FROM (
  SELECT event_id AS "eventId", actor_id AS "actorId", sequence, payload->>'delivery' AS delivery,
         payload->'audienceIds' AS "audienceIds"
  FROM room_events
  WHERE room_id = '{room}'::uuid AND event_type = 'message.created' AND actor_role = 'human'
    AND event_id IN ({ids})
  ORDER BY sequence
) t;
COMMIT;"""
RUNNER_PREFLIGHT = """
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
const [root, file] = process.argv.slice(1);
const { loadPackagedProfile, verifyPackagedSources } =
  await import(pathToFileURL(join(root, 'scripts/lib/codex-packaged-profile.mjs')));
const { profile } = loadPackagedProfile('packaged-v1.1-runtime-compat');
const packet = JSON.parse(readFileSync(file));
verifyPackagedSources(profile, packet, root,
  (command, args) => execFileSync(command, args, { encoding: 'utf8', timeout: 10_000 }).trim());
"""


_DIAGNOSTIC_FIELDS = {
    'phase': {'initialize', 'model/list', 'thread/start', 'thread/resume', 'turn/start', 'turn'},
    'gate': {'not_started', 'request_schema', 'send', 'receive', 'envelope', 'rpc_message',
             'response_schema', 'notification_schema', 'unknown_notification', 'deadline'},
    'method': {'none', 'response', 'unknown', 'warning', 'configWarning', 'remoteControl/status/changed',
               'error', 'thread/started', 'thread/status/changed', 'thread/settings/updated',
               'thread/tokenUsage/updated', 'thread/compacted', 'turn/started', 'turn/completed',
               'turn/plan/updated', 'turn/diff/updated', 'item/started', 'item/completed',
               'item/agentMessage/delta', 'item/reasoning/textDelta', 'item/reasoning/summaryTextDelta',
               'item/reasoning/summaryPartAdded', 'model/rerouted', 'account/rateLimits/updated',
               'rawResponseItem/completed'},
    'code': {'invalid_task_input', 'context_too_large', 'context_mismatch', 'runtime_unavailable',
             'authentication_required', 'session_unavailable', 'timeout', 'conversation_interrupted',
             'execution_failed'},
}
_DIAGNOSTIC_LINE = re.compile(
    rb'codex-native-failure phase=(\S+) gate=(\S+) method=(\S+) code=(\S+)'
)

def collect_worker_diagnostics(output):
    if len(output) > 65536:
        return []
    rows = []
    for line in output.splitlines():
        if len(line) > 256:
            continue
        match = _DIAGNOSTIC_LINE.fullmatch(line)
        if match is None:
            continue
        row = dict(zip(_DIAGNOSTIC_FIELDS, (value.decode('ascii', errors='replace') for value in match.groups())))
        if all(value in _DIAGNOSTIC_FIELDS[field] for field, value in row.items()):
            rows.append(row)
    return rows[-8:]



def validate_live_authority(packet, *, activate):
    require(packet.get('kind') == 'task9-live-packet-v1' and packet.get('scope') == 'provider-live-fixture'
            and packet.get('toolProbesApproved') is False, 'unexpected live procedure scope')
    for key in ('activationApproved', 'providerCallsApproved'):
        require(type(packet.get(key)) is bool and (not activate or packet[key]), 'live approval missing')


def validate_live_tasks(rows, room, requester, expected, *, terminal=False):
    require(isinstance(rows, list) and len(rows) <= len(expected), 'unexpected live task count')
    ids = set()
    for index, (row, (prompt, mode)) in enumerate(zip(rows, expected)):
        require(isinstance(row, dict) and row.get('roomId') == room and row.get('requesterId') == requester
                and row.get('prompt') == prompt and row.get('mode') == mode, 'unexpected live task allocation')
        task = row.get('taskId')
        require(isinstance(task, str) and UUID.fullmatch(task) and task not in ids, 'invalid live task identity')
        ids.add(task)
        state = row.get('state')
        require(state in {'reserved', 'running', 'completed', 'failed'} and
                (not terminal or state in {'completed', 'failed'}), 'live task has not settled')
        require(index + 1 == len(rows) or state == 'completed', 'overlapping live tasks')


class LiveEvidence(PacketEvidence):
    def __init__(self, *, operator, operator_path, runner_source, packet_sha256, **kwargs):
        super().__init__(**kwargs)
        self.operator = operator
        self.operator_path = operator_path
        self.runner_source = runner_source
        self.packet_sha256 = packet_sha256
        self.room = operator['roomId']
        self.recovery_room = self.room
        self.policy = json.loads(self.active_snapshot.reviewed['services'][BROKER]['environment']['THOUGHT_KHORAL_CODEX_POLICY_JSON'])
        self.cases = TURN_CASES if operator.get('alternateSettings') is None else (*TURN_CASES[:2], ALTERNATE, TURN_CASES[-1])
        self.expected = [(sha256(('@codex-agent ' + text).encode()).hexdigest(), mode)
                         for _, mode, text in self.cases]

        default = {key: self.policy[key] for key in ('model', 'reasoningEffort')}
        alternate = operator.get('alternateSettings')
        if alternate is not None:
            alternate = {key: alternate[key] for key in default}
            require(alternate != default, 'alternate settings must differ from the reviewed default')
        turns = [{'promptSha256': prompt, 'mode': mode, **(alternate if label == ALTERNATE[0] else default)}
                 for ((label, _, _), (prompt, mode)) in zip(self.cases, self.expected)]
        scope = {'roomId':self.room, 'requesterId':ACTORS['leo'], 'turns':turns}
        recovery_policy = self.recovery_render['services'][BROKER].get('environment', {}).get('THOUGHT_KHORAL_CODEX_POLICY_JSON')
        require(self.policy.get('fixtureScope') == scope and
                (recovery_policy is None or 'fixtureScope' not in json.loads(recovery_policy)),
                'broker fixture admission differs from approved live turns')

    def attempt_identity(self, run_id):
        return {**super().attempt_identity(run_id), 'packetSha256': self.packet_sha256}

    def read_database(self, commands, statement, *, shutdown=False):
        psql = ('export PGOPTIONS="-c default_transaction_read_only=on -c statement_timeout=5000"; '
                'exec psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -X -Atq -v ON_ERROR_STOP=1 -c "$1"')
        return commands.run(['podman', 'exec', self.pg_id, '/bin/sh', '-ec', psql,
                             'task9-live-probe', statement], shutdown=shutdown).stdout

    def tasks(self, commands, *, shutdown=False, terminal=False):
        rows = json.loads(self.read_database(commands, TASK_SQL, shutdown=shutdown))
        validate_live_tasks(rows, self.room, ACTORS['leo'], self.expected, terminal=terminal)
        return rows

    def verify_catalog(self, commands):
        reviewed = self.policy['models']
        admitted = {model['id']: set(model['reasoningEfforts']) for model in reviewed}
        require(len(admitted) == len(reviewed), 'duplicate models in the reviewed live catalog')
        for actor in ('alice', 'bob'):
            models, defaults = self.read_catalog_and_defaults(actor, commands, room=self.room)
            catalog_ready(models, defaults, admitted, self.policy['model'], self.policy['reasoningEffort'],
                          catalog_revision=self.policy['catalogRevision'], room=self.room, agent=CODEX_AGENT)

    def preflight(self, commands, active_bindings):
        super().preflight(commands, active_bindings)
        commands.run(['node', '--input-type=module', '-e', RUNNER_PREFLIGHT, self.runner_source, str(self.operator_path)])
        # The reviewed room must start without existing messages. The shared
        # window checks global database and worker quiescence before startup.
        room_query = f"BEGIN READ ONLY; SELECT count(*) FROM room_events WHERE room_id = '{self.room}'::uuid; COMMIT;"
        require(self.read_database(commands, room_query).strip() == b'0', 'reviewed live room is not empty')
        require(not Path(self.operator['evidenceFile']).exists(), 'runner evidence destination already exists')

    def runner_result(self, commands, tasks, restart):
        result = read_private_json(Path(self.operator['evidenceFile']))
        require(result.get('gate') == 'passed' and result.get('roomId') == self.room
                and result.get('evidenceClass') == 'live-provider-operator-assisted'
                and result.get('acceptanceProfile', {}).get('id') == PROFILE
                and result.get('workerImageDigest') == self.operator['workerImageDigest']
                and result.get('brokerImageDigest') == self.operator['brokerImageDigest']
                and result.get('revisions') == self.operator['revisions']
                and result.get('workerRestart') == restart, 'live runner evidence does not match the reviewed execution')
        checks = result.get('checks')
        require(isinstance(checks, list) and len(checks) == len(tasks) == len(self.cases), 'live cases or receipts incomplete')
        for check, task, (label, _, _) in zip(checks, tasks, self.cases):
            require(isinstance(check, dict) and check.get('label') == label
                    and all(field in check and json.dumps(check[field], sort_keys=True) == json.dumps(task[field], sort_keys=True)
                            for field in TASK_RESULT_FIELDS)
                    and all(UUID.fullmatch(task[field] or '') for field in ('conversationId', 'replyEventId'))
                    and task['state'] == 'completed'
                    and check.get('expectedCodesPresent') is True
                    and check.get('targetedCanaryAbsentFromReply') is True, 'live runner case differs from task evidence')
        self.verify_fixture_messages(commands, result.get('fixtureMessages'), tasks)
        return {'room': self.room, 'runnerCases': [case[0] for case in self.cases],
                'manualAcceptanceReviewRequired': True}

    def verify_fixture_messages(self, commands, checks, tasks):
        require(isinstance(checks, list) and len(checks) == len(FIXTURE_MESSAGES) and
                all(isinstance(check, dict) for check in checks), 'fixture replay evidence is incomplete')
        ids = [check.get('eventId') for check in checks]
        require(UUID.fullmatch(self.room) and all(isinstance(value, str) and UUID.fullmatch(value) for value in ids)
                and len(set(ids)) == len(ids),
                'fixture replay event IDs are invalid')
        query = FIXTURE_MESSAGE_SQL.format(room=self.room, ids=', '.join(f"'{value}'::uuid" for value in ids))
        persisted = json.loads(self.read_database(commands, query))
        require(len(persisted) == len(checks), 'fixture messages absent from the reviewed room')
        for check, row, (label, actor, delivery) in zip(checks, persisted, FIXTURE_MESSAGES):
            require(check == {**row, 'label':label} and type(check['sequence']) is int and
                    row['actorId'] == ACTORS[actor] and row['delivery'] == delivery,
                    'fixture replay does not match persisted message metadata')
            audience = row['audienceIds']
            require(isinstance(audience, list) and (not audience if delivery == 'room' else
                    len(audience) > 1 and len(set(audience)) == len(audience) and row['actorId'] in audience
                    and CODEX_AGENT not in audience), 'fixture message has unexpected audience')
        fact, correction, canary, intervening = (row['sequence'] for row in persisted)
        require(0 < fact < correction < canary < tasks[0]['triggerSequence'] < tasks[0]['replySequence']
                < intervening < tasks[1]['triggerSequence'], 'fixture message order differs from the reviewed execution')

    def final_acknowledgements(self, commands, tasks):
        expected = {}
        for task in tasks:
            ack = task['acknowledgement']
            require(isinstance(ack, dict) and all(ack.get(key) == task[key]
                    for key in ('taskId', 'conversationId', 'replyEventId')), 'broker acknowledgement differs from task')
            expected[task['taskId']] = ack
        require(expected, 'no completed tasks to reconcile')
        scope = [self.room, json.dumps(expected)]
        # The mediator persists its final phase after the worker accepts the ack.
        for user, script in (('10001:10001', MEDIATOR_CHECK), ('10003:10003', WORKER_CHECK)):
            result = self._retained_probe(commands, user, script, scope, shutdown=False)
            require(result.keys() == {'acknowledged'} and type(result['acknowledged']) is bool,
                    'unexpected acknowledgement probe response')
            if not result['acknowledged']:
                return False
        return True


class LiveAdapter(LocalAdapter):
    provider_capable = True

    @property
    def provider_network(self):
        return self.network_names['fresh']

    def preflight(self, inputs):
        render = self.active.reviewed
        require([name for name, cfg in render['services'].items() if PROVIDER_NETWORK in (cfg.get('networks') or {})] == [OWNER],
                'only the namespace owner may attach to the provider network')
        self.require_shared_namespaces(inputs.active)
        fresh = ip_network(self.network_names['freshSubnet'])
        require(isinstance(fresh, IPv4Network) and fresh.is_private and self.network_names['freshGateway'] == str(fresh.network_address + 1),
                'invalid reviewed provider network')
        inventory = super().preflight(inputs)
        networks = self.commands.run(['podman','network','ls','--format','{{.Name}}']).stdout.decode().split()
        for name in networks:
            network, = json.loads(self.commands.run(['podman','network','inspect',name]).stdout)
            require(not any(fresh.overlaps(ip_network(subnet['subnet'])) for subnet in network.get('subnets', [])),
                    'reviewed provider subnet overlaps a local network')
        return inventory

    @staticmethod
    def require_shared_namespaces(expected):
        for name in expected.keys() & {WORKER, PROXY}:
            require(all(expected[name][mode] == f'attempt:{OWNER}' for mode in ('pidMode', 'networkMode')),
                    f'{name}: must join the captured provider owner namespaces')

    def resolve_runtime(self, expected, started):
        self.require_shared_namespaces(expected)
        return super().resolve_runtime(expected, started)

    def inspect_isolation(self, identifier):
        snapshot, attachments, dns, rules = super().inspect_isolation(identifier)
        network = self._network(self.provider_network)
        require(network['id'] == attachments[self.provider_network]['id'] and network.get('driver') == 'bridge' and
                network.get('labels', {}).get(RUN_LABEL) == self.run_id and
                isinstance(network.get('containers'), dict) and network['containers'].keys() == {identifier},
                'provider bridge membership differs from the captured namespace owner')
        return snapshot, attachments, dns, rules

    def network_owner_labels(self):
        return ['--label', f'{RUN_LABEL}={self.run_id}']

    def remove_live_network(self):
        name = self.provider_network
        probe = self.commands.run(['podman','network','exists',name], check=False, shutdown=True)
        if probe.returncode == 1:
            return
        require(probe.returncode == 0, 'could not inspect the owned provider network')
        network = self._network_shutdown(name)
        require(network.get('labels', {}).get(RUN_LABEL) == self.run_id and not network.get('containers'),
                'provider network is not owned or still has attachments')
        require(network.get('subnets') == [{'subnet': self.network_names['freshSubnet'],
                                           'gateway': self.network_names['freshGateway']}], 'provider subnet changed')
        require(re.fullmatch(r'[a-f0-9]{64}', network['id']), 'provider network ID is not exact')
        self.commands.run(['podman','network','rm',network['id']], shutdown=True)
        require(self.commands.run(['podman','network','exists',name], check=False, shutdown=True).returncode == 1,
                'provider network cleanup was not verified')

    def _network_shutdown(self, name):
        network, = json.loads(self.commands.run(['podman','network','inspect',name], shutdown=True).stdout)
        require(network.get('internal') is False and network.get('name') == name, 'wrong provider network during recovery')
        return network

    def sample_live_tasks(self, ready):
        rows = self.evidence.tasks(self.commands)
        require(ready or not rows, 'live task appeared before the operator handoff')
        require(len(rows) <= 1 or self.restart is not None, 'continuation preceded the supervised restart')
        if not ready:
            self.evidence.verify_catalog(self.commands)
        return rows

    def restart_worker(self, window, deadline):
        require(self.restart is None, 'duplicate worker restart')
        rows = self.sample_live_tasks(True)
        require(len(rows) == 1 and rows[0]['state'] == 'completed', 'restart requires only the completed baseline')
        identifier = window.started[WORKER]
        before = self.inspect(identifier)
        self._attempt_owned(WORKER, before)
        bindings = self.resolve_runtime({WORKER: window.inputs.active[WORKER]}, window.started)[WORKER]
        verify_bindings(WORKER, before, bindings)
        entrypoint = self.active.reviewed['services'][WORKER]['entrypoint']
        epoch = int(deadline.expires_utc.timestamp())
        verify_lease(before['Config'], entrypoint, epoch)
        require(window._isolation(window.started[OWNER]) == window.isolation_baseline, 'isolation changed before restart')
        self.commands.run(['podman','restart','--time','2',identifier], timeout=20)
        self.wait_running(WORKER, identifier, bindings['healthcheck'])
        after = self.inspect(identifier)
        self._attempt_owned(WORKER, after)
        verify_bindings(WORKER, after, bindings)
        verify_lease(after['Config'], entrypoint, epoch)
        require(after['Config']['Timeout'] == window.engine_limits[WORKER], 'worker timeout changed on restart')
        before_start, after_start = before['State']['StartedAt'], after['State']['StartedAt']
        require(before_start != after_start, 'worker was not restarted')
        old = window.runtime_baseline[WORKER]
        require(old[:2] == (identifier, before_start), 'worker changed outside the supervised restart')
        window.runtime_baseline = {**window.runtime_baseline, WORKER: (identifier, after_start, old[2])}
        window.sample(deadline)
        self.restart = {'startedBefore':before_start, 'startedAfter':after_start}
        identity = self.evidence.attempt_identity(self.run_id)
        publish_private(self.directory/RESTART_RECEIPT, json.dumps({**identity, **self.restart}).encode())

    restart = None

    def observe_live(self, window, deadline):
        next_sample = deadline.clock()
        identity = self.evidence.attempt_identity(self.run_id)
        while True:
            deadline.timeout(1)
            if self.restart is None and (self.directory/RESTART_REQUEST).exists():
                require(read_private_json(self.directory/RESTART_REQUEST) == identity, 'invalid worker restart request')
                self.restart_worker(window, deadline)
            if deadline.clock() >= next_sample:
                window.sample(deadline)
                next_sample = deadline.clock() + 5
            if (self.directory/RUNNER_FINISHED).exists():
                require(read_private_json(self.directory/RUNNER_FINISHED) == identity, 'invalid final evidence handoff')
                require(self.restart is not None, 'supervised restart evidence missing')
                tasks = self.sample_live_tasks(True)
                result = self.evidence.runner_result(self.commands, tasks, self.restart)
                if self.evidence.final_acknowledgements(self.commands, tasks):
                    deadline.timeout(1)
                    return result
            time.sleep(deadline.timeout(.5))

    def recovery_inventory(self, captured):
        items = super().recovery_inventory(captured)
        worker = items.get(WORKER)
        if worker is not None:
            try:
                result = self.commands.run(['podman', 'logs', '--tail=40', worker['Id']],
                                           timeout=2, shutdown=True)
                rows = collect_worker_diagnostics(result.stdout + b'\n' + result.stderr)
                if rows:
                    publish_private(self.directory/'worker-diagnostics.private.json',
                                    json.dumps({'attempt': self.run_id, 'errors': rows}).encode())
            except Exception:
                # Diagnostic access is best-effort and must not delay recovery.
                pass
        return items

    def check_live_recovery(self):
        tasks = self.evidence.tasks(self.commands, shutdown=True, terminal=True)
        self.evidence.check_worker_and_mediator_quiescence(
            self.commands, shutdown=True, retained_room=self.evidence.room,
            terminal_tasks={task['taskId']: task['state'] for task in tasks})


class LiveWindow(BrowserWindow):
    def __init__(self, adapter, inputs, *, initial, base_ids):
        super().__init__(adapter, inputs)
        self.initial = initial
        self.base_ids = base_ids
        self.ready = False

    def initial_bindings(self, items):
        require({name: items[name]['Id'] for name in BASE} == self.base_ids, 'reviewed base container IDs changed')
        return self.initial

    def verify_network(self, snapshot, attachments, dns_servers):
        verify_namespace(snapshot, attachments, dns_servers, self.network_ids,
                         provider_network=self.adapter.provider_network)

    def set_ready(self, ready):
        super().set_ready(ready)
        self.ready = ready

    def sample_application(self):
        self.adapter.sample_live_tasks(self.ready)

    def observe(self, deadline):
        return self.adapter.observe_live(self, deadline)

    def shutdown(self, deadline, restore_original):
        try:
            super().shutdown(deadline, True)
        finally:
            if self.mutation_started:
                self.adapter.remove_live_network()

    def check_recovery_work(self):
        self.adapter.check_live_recovery()


def exact_loopback_port(ports, port):
    return ports in ([f'127.0.0.1:{port}:8080'],
                     [{'host_ip': '127.0.0.1', 'published': str(port), 'target': 8080, 'protocol': 'tcp'}])


def validate_live_project(packet, broker_origin):
    active, recovery = packet['activeRender'], packet['recoveryRender']
    project = active['name']
    require(project in {BASE_PROJECT, FIXTURE_PROJECT} and recovery['name'] == project,
            'active and recovery projects must agree')
    broker_port = FIXTURE_PORTS[BROKER] if project == FIXTURE_PROJECT else 8080
    require(broker_origin == f'http://127.0.0.1:{broker_port}' and
            all(exact_loopback_port(render['services'][BROKER].get('ports', []), broker_port) for render in (active, recovery)),
            'runner broker origin must match the exact reviewed loopback binding')
    if project == FIXTURE_PROJECT:
        require(all(name.startswith('task9-warning-fixture-') for name in
                    (packet['stateVolume'], *packet['protectedVolumes'].values())),
                'isolated project requires dedicated state and database volumes')
        for render in (active, recovery):
            require(all(net.get('name', f'{project}_{key}').startswith(f'{project}_')
                        for key, net in render['networks'].items()), 'isolated project cannot attach shared networks')
            for service, cfg in render['services'].items():
                require(cfg.get('container_name', container_name(service, project)) == container_name(service, project),
                        'isolated service cannot use a shared container name')
                port = FIXTURE_PORTS.get(service)
                ports = cfg.get('ports', [])
                if port is None:
                    require(not ports, 'isolated service may not publish a port')
                else:
                    require(exact_loopback_port(ports, port),
                            'isolated service must use its dedicated loopback port')
    return project


def read_live_operator_packet(packet):
    operator_path = Path(packet['liveOperatorPacket'])
    require(operator_path.is_absolute() and packet['fileSha256'].get(str(operator_path)), 'live operator packet must be pinned')
    return operator_path, read_reviewed_packet(operator_path, packet['fileSha256'][str(operator_path)])


def build_live_window(packet, packet_sha256):
    operator_path, operator = read_live_operator_packet(packet)
    project = validate_live_project(packet, operator.get('brokerOrigin'))
    require(operator.get('acceptanceProfile') == PROFILE and operator.get('toolProbesApproved') is False
            and all(operator.get(key) is packet[key] for key in ('activationApproved', 'providerCallsApproved'))
            and operator.get('workerContainer') == container_name(WORKER, project)
            and operator.get('postgresContainer') == container_name(POSTGRES, project)
            and operator.get('agentId') == CODEX_AGENT
            and operator.get('workerImageDigest') == packet['images'][WORKER]
            and operator.get('brokerImageDigest') == packet['images'][BROKER]
            and operator.get('fixtureActorIds') == ACTORS
            and Path(operator['evidenceFile']) == Path(packet['runDirectory'])/'live-runner.private.json'
            and UUID.fullmatch(operator.get('roomId', '')), 'live operator scope differs from supervisor')
    runner_commit = operator.get('revisions', {}).get('platform')
    root = str(Path(__file__).resolve().parents[2])
    require(root in packet['sources'], 'live supervisor source must be pinned')
    runner_source = packet['liveRunnerSource']
    require(packet['sources'].get(runner_source) == runner_commit and
            re.fullmatch(r'[a-f0-9]{40}', runner_commit or ''), 'live runner revision must be pinned')
    require(set(packet['baseContainerIds']) == set(packet['runtimeBindings']['initial']) == set(BASE),
            'complete current base bindings required')
    return build_window(packet, evidence_type=partial(LiveEvidence, operator=operator, operator_path=operator_path,
                                                        runner_source=runner_source, packet_sha256=packet_sha256,
                                                        catalog_ports=(FIXTURE_PORTS[KEYCLOAK], FIXTURE_PORTS[UI])
                                                        if project == FIXTURE_PROJECT else (8081, 8082)),
                        adapter_type=LiveAdapter, window_type=partial(LiveWindow, initial=packet['runtimeBindings']['initial'],
                                                                      base_ids=packet['baseContainerIds']))


def handoff(argv):
    parser = argparse.ArgumentParser(description='Send a private handoff to the supervised live window')
    actions = parser.add_subparsers(dest='action', required=True)
    for action in ('restart-worker', 'runner-finished', 'browser-recovered'):
        command = actions.add_parser(action)
        command.add_argument('packet', type=Path)
        command.add_argument('--sha256', required=True)
        if action == 'browser-recovered':
            command.add_argument('--actor', choices=('alice', 'bob'), required=True)
            command.add_argument('--connected', action='store_true')
    args = parser.parse_args(argv)
    packet = read_reviewed_packet(args.packet, args.sha256)
    validate_live_authority(packet, activate=True)
    directory = private_directory(Path(packet['runDirectory']))
    state_root = private_directory(Path.home()/'.local/state/thoughtkhoral/task9')
    require(directory.is_relative_to(state_root) and args.packet.resolve().is_relative_to(state_root),
            'handoff and packet must be inside the private state root')
    identity = {'attempt':packet['runId'], 'packetSha256':args.sha256}
    if args.action == 'browser-recovered':
        _, operator = read_live_operator_packet(packet)
        require(UUID.fullmatch(operator['roomId']), 'invalid live recovery room')
        recovered(directory, packet['runId'], args.actor, args.connected,
                  room=operator['roomId'], packet_sha256=args.sha256)
        return 0

    def verify_ready():
        marker = read_private_json(directory/READY_MARKER)
        require(all(marker.get(key) == value for key, value in identity.items()),
                'live supervisor is not ready for this reviewed packet')
        require(datetime.now(timezone.utc) < datetime.fromisoformat(marker['workEndsAt']),
                'live operator window has ended')

    filename = RESTART_REQUEST if args.action == 'restart-worker' else RUNNER_FINISHED
    publish_private(directory/filename, json.dumps(identity).encode(), before_publish=verify_ready)
    return 0


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] in {'restart-worker', 'runner-finished', 'browser-recovered'}:
        try:
            return handoff(args)
        except Exception as error:
            print(json.dumps({'status':'failed', 'stage':'live-handoff', 'errorType':type(error).__name__}), file=sys.stderr)
            return 1
    return run_packet(args, validator=validate_live_authority, builder=build_live_window,
                      description=__doc__, provider_calls=True)


if __name__ == '__main__':
    sys.exit(main())
