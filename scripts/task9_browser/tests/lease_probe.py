"""Disposable network-none Podman proof. Run as a module from the repo root."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import tempfile
import time
import uuid

from scripts.task9_browser.execution import ComposeSnapshot
from scripts.task9_browser.lease import LEASE_ENV, lease_entrypoint, verify_lease

IMAGES = {
    'namespace-and-proxy':'sha256:54dc5c7d649e486bff7f5f8821050b800ae5cb454cd8496a9f93ce0047d07cf1',
    'worker':'sha256:1ac229b25167845b4d7cec217304f3064b02d65d60c53f35b07c5ae3e3683b3b',
    'mediator':'sha256:b1b7f66c41ee138969e0e3f943417dd7caf1c1142628a8b19948a303524349f9',
}
WORK = 'printf "fixture-work-started\\n"; exec /bin/sleep 60'


def run(*argv):
    return subprocess.run(argv, capture_output=True, check=True, timeout=30).stdout


def probe(role, image, *, late):
    project = 'task9-lease-' + uuid.uuid4().hex[:12]
    label = 'org.thoughtkhoral.task9-offline=' + project
    with tempfile.TemporaryDirectory(prefix=project) as directory:
        cfg = Path(directory) / 'compose.json'
        cutoff = datetime.now(timezone.utc) + timedelta(seconds=4 if late else 9)
        expiry = cutoff.isoformat().replace('+00:00', 'Z')
        entrypoint = lease_entrypoint(['/bin/sh', '-ec', WORK])
        snapshot = ComposeSnapshot({'name': project, 'services': {'fixture': {
            'image': image, 'network_mode': 'none', 'entrypoint': entrypoint,
            'command': [], 'read_only': True, 'cap_drop': ['ALL'],
            'security_opt': ['no-new-privileges:true'], 'restart': 'no',
            'environment': {LEASE_ENV: '0'},
        }}}, cfg, leased_services=('fixture',))
        snapshot.freeze(snapshot.bound_render(expiry), expiry)
        try:
            run('podman-compose', '-f', str(cfg), '--podman-run-args', f'--label {label} --timeout=25',
                'up', '--no-build', '--pull', 'never', '--no-recreate', '--no-start', '--no-deps', 'fixture')
            item = json.loads(run('podman', 'inspect', project + '_fixture_1'))[0]
            assert item['Config']['Labels']['org.thoughtkhoral.task9-offline'] == project
            identifier = item['Id']
            verify_lease(item['Config'], entrypoint, int(cutoff.timestamp()))
            assert not item['State']['Running'] and not item['Config']['Cmd']
            if late:
                # The controller client times out while the engine has not yet
                # acknowledged start. A stop sweep sees a configured container.
                try:
                    subprocess.run(['/bin/sleep', '1'], timeout=.05, check=True)
                except subprocess.TimeoutExpired:
                    pass
                else:
                    raise AssertionError('controller timeout was not reproduced')
                assert not json.loads(run('podman', 'inspect', identifier))[0]['State']['Running']
                time.sleep(max(0, cutoff.timestamp() - time.time()) + .25)
            run('podman', 'start', identifier)
            status = int(run('podman', 'wait', identifier))
            logs = run('podman', 'logs', identifier)
            if late:
                assert status == 124 and b'fixture-work-started' not in logs
            else:
                assert status != 0 and b'fixture-work-started' in logs and time.time() < cutoff.timestamp()
            return {'imageRole':role, 'late': late, 'status': status, 'workloadRan': b'fixture-work-started' in logs,
                    'actualEntryPointAndExpiryVerified': True}
        finally:
            owned = json.loads(run('podman', 'ps', '-a', '--filter', f'label={label}', '--format', 'json'))
            for item in owned:
                assert item['Labels']['org.thoughtkhoral.task9-offline'] == project
                identifier = item['Id']
                if item['State'] == 'running':
                    run('podman', 'stop', '--time', '0', identifier)
                run('podman', 'rm', identifier)
            assert not json.loads(run('podman', 'ps', '-a', '--filter', f'label={label}', '--format', 'json'))


if __name__ == '__main__':
    print(json.dumps([probe(role,image,late=late) for role,image in IMAGES.items() for late in (False,True)], indent=2))
