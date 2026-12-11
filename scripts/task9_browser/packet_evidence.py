"""Read-only operator packet callbacks for the Codex browser supervisor."""
from datetime import timedelta
import json
import os
from pathlib import Path
import re
import secrets
import stat
import sys
import time

from .catalog import CatalogProbe, FIXTURE_ACTORS
from .execution import publish_private
from .gates import ObservationGate, observation_gate, require
from .window import FIXTURE_ROOM, MEDIATOR, WORKER

MAX_PRIVATE_JSON = 1024 * 1024
BROWSER_CHECKS = ('pkce-callback-entry-reload', 'ordinary-and-targeted-noninvocation',
                  'codex-targeted-delivery-refusal', 'initial-defaults-and-disclosure')
READY_MARKER = 'ready-for-browser.marker'
RECOVERY_REQUEST = 'browser-recovery-request.json'
ZERO_SQL = """BEGIN READ ONLY;
SELECT json_build_object('conversations',(SELECT count(*) FROM agent_conversations),
                         'tasks',(SELECT count(*) FROM conversation_tasks));
COMMIT;"""
# Copy the database and its journals together from a read-only mount. The
# database opens only inside disposable tmpfs. Missing/unclassified state fails.
WORKER_CHECK = '''
import json, pathlib, shutil, sqlite3, sys, tempfile
root = pathlib.Path('/source/receipts')
files = list(root.iterdir())
allowed = {'worker.sqlite', 'worker.sqlite-wal', 'worker.sqlite-shm', 'worker.sqlite-journal', 'worker.owner'}
if root.is_symlink() or not all(p.is_file() and not p.is_symlink() and p.name in allowed for p in files):
    raise SystemExit(1)
if not (root/'worker.sqlite').is_file():
    raise SystemExit(1)
before = {p.name: (p.stat().st_size,p.stat().st_mtime_ns) for p in files}
with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
    dest = pathlib.Path(tmp)
    for p in files:
        shutil.copyfile(p, dest/p.name)
    conn = sqlite3.connect((dest/'worker.sqlite').as_uri()+'?mode=ro',uri=True)
    if len(sys.argv) == 1:
        counts = {t: conn.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in ('conversations','receipts')}
    else:
        room = sys.argv[1]
        counts = {
            'pendingReceipts': conn.execute("SELECT count(*) FROM receipts WHERE phase IN ('reserved','running')").fetchone()[0],
            'pendingConversations': conn.execute("SELECT count(*) FROM conversations WHERE state IN ('reserved','running','pending_ack')").fetchone()[0],
            'foreignReceipts': conn.execute('SELECT count(*) FROM receipts WHERE room_id <> ?', (room,)).fetchone()[0],
            'foreignConversations': conn.execute('SELECT count(*) FROM conversations WHERE room_id <> ?', (room,)).fetchone()[0],
        }
        if len(sys.argv) == 3:
            expected = json.loads(sys.argv[2])
            acknowledged = {task: json.loads(ack) for task, ack in conn.execute(
                "SELECT task_id, ack FROM receipts WHERE room_id=? AND phase='completed' AND ack IS NOT NULL", (room,))}
            if any(expected.get(task) != ack for task, ack in acknowledged.items()):
                raise SystemExit(1)
            ready = not any(counts.values()) and acknowledged == expected
    conn.close()
after = {p.name: (p.stat().st_size,p.stat().st_mtime_ns) for p in root.iterdir()}
if len(sys.argv) == 3:
    print(json.dumps({'acknowledged': before == after and ready}))
else:
    if before != after or any(counts.values()):
        raise SystemExit(1)
    print(json.dumps(counts))
'''
MEDIATOR_CHECK = '''
import json, pathlib, re, sys
root = pathlib.Path('/source/mediator')
if not root.is_dir() or root.is_symlink():
    raise SystemExit(1)
if len(sys.argv) == 1:
    if any(not child.is_dir() or child.is_symlink() for child in root.rglob('*')):
        raise SystemExit(1)
else:
    room, tasks = sys.argv[1:]
    tasks = json.loads(tasks)
    seen = set()
    awaiting_ack = bool(tasks) and all(isinstance(expected, dict) for expected in tasks.values())
    saving = False
    for child in root.rglob('*'):
        if child.is_dir() and not child.is_symlink():
            continue
        task = child.stem
        if (awaiting_ack and child.parent == root and not child.is_symlink() and child.suffix == '.tmp' and
                re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', task)):
            # An atomic mediator save may be in flight while polling live state.
            saving = True
            continue
        if (child.is_symlink() or not child.is_file() or child.parent != root or
                child.suffix != '.json' or task not in tasks or child.stat().st_size > 1024 * 1024):
            raise SystemExit(1)
        record = json.loads(child.read_bytes())
        binding, update = record['binding'], record['update']
        if (binding['roomId'] != room or binding['taskId'] != task or update['taskId'] != task):
            raise SystemExit(1)
        if tasks[task] == 'failed':
            settled = (record['phase'] == 'interrupted' and update['kind'] == 'failed' and
                       record['result'] is None and record['runtime_binding'] is None and record['ack'] is None)
        else:
            settled = ((awaiting_ack or tasks[task] == 'completed') and record['phase'] == 'acknowledged' and
                       update['kind'] == 'completed' and isinstance(record['result'], dict) and
                       update['data'] == record['result'] and isinstance(record['runtime_binding'], dict) and
                       isinstance(record['ack'], dict) and record['ack']['taskId'] == task)
        if awaiting_ack:
            if settled:
                if record['ack'] != tasks[task]:
                    raise SystemExit(1)
                seen.add(task)
        elif not settled:
            raise SystemExit(1)
    if awaiting_ack:
        print(json.dumps({'acknowledged': not saving and seen == tasks.keys()}))
        raise SystemExit(0)
print(json.dumps({'pendingRecovery': 0}))
'''


def read_private_bytes(path, maximum=MAX_PRIVATE_JSON):
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(descriptor, 'rb') as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and
                info.st_mode & 0o077 == 0 and 0 < info.st_size <= maximum, 'expected owner-only evidence file')
        raw = stream.read(maximum + 1)
        require(len(raw) == info.st_size, 'evidence file changed during read')
    return raw


def read_private_json(path, maximum=MAX_PRIVATE_JSON):
    return json.loads(read_private_bytes(path, maximum))


def validate_browser_report(report, run_id):
    actors = report.get('fixtureHumans')
    turns = report.get('turnsSubmitted')
    require(report.get('attempt') == run_id and report.get('room') == FIXTURE_ROOM and
            isinstance(actors, list) and len(actors) == len(FIXTURE_ACTORS) and
            all(isinstance(actor, str) for actor in actors) and set(actors) == FIXTURE_ACTORS and
            type(turns) is int and turns == 0 and
            report.get('checks') == dict.fromkeys(BROWSER_CHECKS, 'passed'),
            'incomplete or mismatched browser observations')
    return {key: report[key] for key in ('attempt', 'room', 'fixtureHumans', 'turnsSubmitted', 'checks')}


class BrowserEvidence:
    recovery_room = FIXTURE_ROOM

    def __init__(self, directory):
        self.directory = Path(directory)

    def attempt_identity(self, run_id):
        return {'attempt': run_id}

    def mark_ready(self, run_id, deadline):
        marker = {**self.attempt_identity(run_id), 'expiresAt': deadline.expires_utc.isoformat(),
                  'workEndsAt': deadline.work_ends_utc.isoformat()}
        publish_private(self.directory / READY_MARKER, json.dumps(marker).encode())

    def browser_observations(self, run_id):
        failure = self.directory / 'browser-failed.json'
        require(not failure.exists(), 'operator reported failed browser observation')
        path = self.directory / 'browser-complete.json'
        if not path.exists():
            return None
        ready = self.directory / READY_MARKER
        require(ready.exists() and read_private_json(ready).get('attempt') == run_id,
                'observation does not have a matching ready marker')
        require(path.stat().st_mtime_ns >= ready.stat().st_mtime_ns, 'browser observation preceded readiness')
        report = read_private_json(path)
        require(report.get('attempt') == run_id, 'browser observation belongs to another attempt')
        return report

    def request_recovery(self, run_id, expires_utc):
        request = {**self.attempt_identity(run_id), 'challenge': secrets.token_urlsafe(24), 'room': self.recovery_room,
                   'expiresAt': expires_utc.isoformat()}
        publish_private(self.directory / RECOVERY_REQUEST, json.dumps(request).encode())
        return request

    def check_recovery(self, request):
        path = self.directory / 'browser-recovered.json'
        if not path.exists():
            return False
        reply = read_private_json(path)
        require(reply.keys() == request.keys() | {'connected', 'actor'} and
                all(reply.get(k) == v for k, v in request.items()) and
                reply['connected'] is True and reply['actor'] in FIXTURE_ACTORS,
                'browser recovery evidence is incomplete or stale')
        return True

    def verify_restored_browser(self, run_id, deadline, *, shutdown_reserve=0):
        def remaining(maximum):
            return deadline.timeout(maximum, shutdown=True, reserve=shutdown_reserve)

        remaining(1)
        cutoff = deadline.expires_utc - timedelta(seconds=shutdown_reserve)
        request = self.request_recovery(run_id, cutoff)
        while True:
            remaining(1)
            if self.check_recovery(request):
                remaining(1)
                return True
            time.sleep(remaining(.5))


class PacketEvidence(BrowserEvidence):
    """Consume only inputs bound by the reviewed operator packet.

    The caller supplies the reviewed snapshots and fingerprints. Preflight
    rechecks their commits, credentials, local schema and protected state.
    """
    def __init__(self, *, directory, sources, platform, pg_id, probe_image, state_volume,
                 active_snapshot, recovery_render, fixture_passwords, catalog_ports=(8081, 8082)):
        super().__init__(directory)
        require(re.fullmatch(r'[a-f0-9]{64}', pg_id), 'exact protected PostgreSQL ID required')
        require(re.fullmatch(r'sha256:[a-f0-9]{64}', probe_image), 'exact probe image required')
        require(re.fullmatch(r'[a-zA-Z0-9_.-]+', state_volume), 'invalid reviewed state volume name')
        require(Path(platform) in sources, 'platform source must be pinned')
        self.sources = sources
        self.platform = Path(platform)
        self.pg_id = pg_id
        self.probe_image = probe_image
        self.state_volume = state_volume
        self.active_snapshot = active_snapshot
        self.recovery_render = recovery_render
        self.fixture_passwords = fixture_passwords
        self.catalog_ports = catalog_ports

    def preflight(self, commands, active_bindings):
        for path, commit in self.sources.items():
            require(re.fullmatch(r'[a-f0-9]{40}', commit), 'exact source commit required')
            head = commands.run(['git', '-C', str(path), 'rev-parse', 'HEAD']).stdout.decode().strip()
            dirty = commands.run(['git', '-C', str(path), 'status', '--porcelain', '--untracked-files=all']).stdout
            require(head == commit and not dirty, 'source identity or cleanliness changed')
        commands.run(['python3', str(self.platform/'scripts/check-codex-inputs.py')])
        commands.run(['node', str(self.platform/'scripts/check-codex-schema.mjs'), self.pg_id])
        volume = json.loads(commands.run(['podman', 'volume', 'inspect', self.state_volume]).stdout)
        require(len(volume) == 1 and volume[0]['Name'] == self.state_volume and
                volume[0].get('Mountpoint', '').startswith('/'), 'state volume unavailable')
        mountpoint = Path(volume[0]['Mountpoint'])
        for name, relative, target in (
            (WORKER, 'native', '/var/lib/thought-khoral-codex/native'),
            (WORKER, 'receipts', '/var/lib/thought-khoral-codex/receipts'),
            (WORKER, 'admission', '/run/codex-admission'),
            (MEDIATOR, 'mediator', '/var/lib/thought-khoral-mediator'),
        ):
            matches = [m for m in active_bindings[name]['mounts'] if m['Destination'] == target]
            require(len(matches) == 1 and matches[0]['Source'] == str(mountpoint/relative),
                    'recovery probe volume differs from reviewed state bindings')

    def render_active(self, expiry, commands):
        return self.active_snapshot.bound_render(expiry)

    def render_recovery(self, commands):
        return self.recovery_render

    def check_database_zero(self, commands, *, shutdown=False):
        psql = 'exec psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -X -Atq -v ON_ERROR_STOP=1 -c "$1"'
        with observation_gate(ObservationGate.DATABASE_COMMAND):
            result = commands.run(['podman', 'exec', self.pg_id, '/bin/sh', '-ec', psql,
                                   'task9-database-probe', ZERO_SQL], shutdown=shutdown)
        with observation_gate(ObservationGate.DATABASE_RESPONSE):
            counts = json.loads(result.stdout)
        with observation_gate(ObservationGate.DATABASE_ZERO):
            require(counts == {'conversations': 0, 'tasks': 0}, 'unexpected conversation allocation')

    def _isolated_probe(self, commands, args, *, shutdown=False):
        argv = ['podman', 'run', '--rm', '--pull=never', '--network=none', '--cap-drop=ALL', '--read-only',
                '--security-opt=no-new-privileges', '--timeout=15', *args]
        return commands.run(argv, timeout=16, shutdown=shutdown).stdout

    def verify_engine_clock(self, commands):
        before = time.time()
        engine = int(self._isolated_probe(commands, ['--entrypoint=/bin/date', self.probe_image, '-u', '+%s']))
        after = time.time()
        require(after - before < 2 and after - 2 <= engine <= before + 1, 'engine clock agreement unverified')

    def _retained_probe(self, commands, user, script, arguments, *, shutdown):
        mount = f'type=volume,source={self.state_volume},destination=/source,readonly'
        result = self._isolated_probe(commands, [f'--user={user}', '--mount', mount, '--tmpfs=/tmp:rw',
                    '--entrypoint=python3', self.probe_image, '-c', script, *arguments], shutdown=shutdown)
        return json.loads(result)

    def check_worker_and_mediator_quiescence(self, commands, *, shutdown, retained_room=None, terminal_tasks=None):
        worker_scope = [retained_room] if retained_room is not None else []
        require((retained_room is None and terminal_tasks is None) or
                (shutdown and retained_room is not None and terminal_tasks is not None),
                'retained recovery scope requires terminal broker evidence')
        mediator_scope = [] if terminal_tasks is None else [retained_room, json.dumps(terminal_tasks)]
        worker_expected = ({'pendingReceipts':0, 'pendingConversations':0, 'foreignReceipts':0, 'foreignConversations':0}
                           if worker_scope else {'conversations':0, 'receipts':0})
        for user, script, arguments, expected in (
            ('10003:10003', WORKER_CHECK, worker_scope, worker_expected),
            ('10001:10001', MEDIATOR_CHECK, mediator_scope, {'pendingRecovery':0}),
        ):
            result = self._retained_probe(commands, user, script, arguments, shutdown=shutdown)
            require(result == expected, 'worker or mediator recovery state is not quiescent')

    def read_catalog_and_defaults(self, actor, commands, room=None):
        require(actor in FIXTURE_ACTORS, 'invalid fixture actor')
        # Keep credentials out of argv and bound the whole sequence even if a
        # local HTTP peer drip-feeds individual socket reads.
        args = [sys.executable, '-m', 'scripts.task9_browser.packet_evidence', actor]
        args.extend((room or FIXTURE_ROOM, *(str(port) for port in self.catalog_ports)))
        results = commands.run(args,
                               data=json.dumps(self.fixture_passwords).encode(), timeout=12)
        return json.loads(results.stdout)


def _catalog_main(actor, room=FIXTURE_ROOM, keycloak_port=8081, ui_port=8082):
    passwords = json.loads(sys.stdin.buffer.read(65536))
    probe = CatalogProbe(f'http://localhost:{keycloak_port}', f'http://localhost:{ui_port}', passwords)
    print(json.dumps(probe.read(actor, lambda: 3, room=room)))


if __name__ == '__main__':
    _catalog_main(*sys.argv[1:])
