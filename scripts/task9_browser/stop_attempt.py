"""Detached shutdown action restricted to opt-ins created by this attempt."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import re
import subprocess
import sys
import time

from .engine import RUN_LABEL, container_name
from .execution import write_private
from .runtime import BASE_PROJECT, FIXTURE_PROJECT
from .window import OPT_IN


def _owned_inventory(run_id, budget, project=BASE_PROJECT):
    p = subprocess.run(['podman', 'ps', '-a', '--filter', f'label={RUN_LABEL}={run_id}', '--format', 'json'],
                       capture_output=True, timeout=budget, check=True)
    owned = []
    malformed = False
    for item in json.loads(p.stdout):
        labels = item['Labels']
        service = labels.get('com.docker.compose.service')
        if labels.get(RUN_LABEL) != run_id or labels.get('com.docker.compose.project') != project:
            continue
        if service not in OPT_IN:
            continue
        identifier = item.get('Id') or ''
        if not re.fullmatch(r'[a-f0-9]{64}', identifier):
            malformed = True
            continue
        if container_name(service, project) not in (item.get('Names') or []):
            malformed = True
        owned.append((service, identifier, item.get('State')))
    return owned, malformed



def _stop(identifier, timeout):
    try:
        return subprocess.run(['podman', 'stop', '--time', '0', identifier], capture_output=True,
                              timeout=timeout).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def main(run_id, run_directory, cutoff, project=BASE_PROJECT):
    if not re.fullmatch(r'[A-Za-z0-9-]+', run_id) or project not in {BASE_PROJECT, FIXTURE_PROJECT}:
        return 1
    # A single absolute cutoff is shared with the supervisor; commands that
    # block in the engine cannot extend it. Engine timers remain independent.
    folder = Path(run_directory)
    readiness_revoked = True
    try:
        (folder / 'ready-for-browser.marker').unlink(missing_ok=True)
    except OSError:
        readiness_revoked = False
    def budget():
        return max(0.01, min(10, cutoff - time.monotonic()))
    try:
        before, malformed_before = _owned_inventory(run_id, budget(), project)
        with ThreadPoolExecutor(max_workers=len(OPT_IN)) as executor:
            pending = {name: executor.submit(_stop, identifier, budget())
                       for name, identifier, state in before if state not in {'exited', 'stopped', 'configured', 'created'}}
        after, malformed_after = _owned_inventory(run_id, budget(), project)
        verified = not (malformed_before or malformed_after) and all(state in {'exited', 'stopped', 'configured', 'created'} for _, _, state in after)
        verified = verified and time.monotonic() < cutoff
        report = {'attempt': run_id, 'stopAttempts': {name: job.result() for name, job in pending.items()},
                  'optInsStopped': verified}
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        report = {'attempt': run_id, 'optInsStopped': False}
    report['readinessRevoked'] = readiness_revoked
    write_private(folder / 'watchdog.private.json', json.dumps(report).encode())
    return int(not (report['optInsStopped'] and readiness_revoked))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2], float(sys.argv[3]), *sys.argv[4:]))
