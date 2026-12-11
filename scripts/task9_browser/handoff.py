"""Rehearse or submit the local operator's Task 9 browser evidence."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import tempfile

from .execution import publish_private
from .gates import GateError, require
from .lifecycle import Deadline
from .packet_evidence import (
    BROWSER_CHECKS, READY_MARKER, RECOVERY_REQUEST, BrowserEvidence, read_private_json, validate_browser_report,
)
from .window import FIXTURE_ROOM

def private_directory(path):
    resolved = path.resolve(strict=True)
    mode = resolved.stat()
    require(path == resolved and resolved.is_dir() and mode.st_uid == os.getuid() and mode.st_mode & 0o077 == 0,
            'expected an absolute owner-only directory')
    return resolved


def current_request(path, attempt, cutoff):
    marker = read_private_json(path)
    require(marker['attempt'] == attempt and datetime.now(timezone.utc) < datetime.fromisoformat(marker[cutoff]),
            'handoff request is stale or belongs to another attempt')
    return marker


def complete(directory, attempt, checks_passed):
    require(checks_passed, 'the operator must confirm all rendered checks passed with zero turns')
    report = {'attempt': attempt, 'room': FIXTURE_ROOM, 'fixtureHumans': ['alice', 'bob'], 'turnsSubmitted': 0,
              'checks': dict.fromkeys(BROWSER_CHECKS, 'passed')}
    publish_private(directory / 'browser-complete.json', json.dumps(report).encode(),
                    before_publish=lambda: current_request(directory / READY_MARKER, attempt, 'workEndsAt'))


def recovered(directory, attempt, actor, connected, *, room=FIXTURE_ROOM, packet_sha256=None):
    require(connected, 'the operator must confirm a fresh fixture-browser connection')

    def read_recovery_request():
        require(not (directory / READY_MARKER).exists(), 'browser recovery requires revoked readiness')
        return current_request(directory / RECOVERY_REQUEST, attempt, 'expiresAt')

    request = read_recovery_request()
    fields = {'attempt', 'room', 'challenge', 'expiresAt'}
    if packet_sha256 is not None:
        fields.add('packetSha256')
    require(request.get('room') == room and request.get('packetSha256') == packet_sha256 and set(request) == fields,
            'invalid recovery request')

    def verify_request():
        require(read_recovery_request() == request, 'recovery request changed before publication')

    report = {**request, 'connected': True, 'actor': actor}
    publish_private(directory / 'browser-recovered.json', json.dumps(report).encode(), before_publish=verify_request)


def rehearse(directory):
    with tempfile.TemporaryDirectory(prefix='.task9-handoff-rehearsal-', dir=directory) as temporary:
        scratch = Path(temporary)
        evidence = BrowserEvidence(scratch)
        attempt = 'disposable-handoff-rehearsal'
        deadline = Deadline(30, 10)
        evidence.mark_ready(attempt, deadline)
        complete(scratch, attempt, checks_passed=True)
        validate_browser_report(evidence.browser_observations(attempt), attempt)
        (scratch / READY_MARKER).unlink()
        request = evidence.request_recovery(attempt, deadline.expires_utc)
        recovered(scratch, attempt, 'alice', connected=True)
        require(evidence.check_recovery(request), 'rehearsed recovery acknowledgement was not accepted')


def main(argv=None, *, state_root=None):
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    for action in ('rehearse', 'complete', 'recovered'):
        command = actions.add_parser(action)
        command.add_argument('directory', type=Path)
        if action != 'rehearse':
            command.add_argument('--attempt', required=True)
        if action == 'complete':
            command.add_argument('--checks-passed', action='store_true')
        if action == 'recovered':
            command.add_argument('--actor', choices=('alice', 'bob'), required=True)
            command.add_argument('--connected', action='store_true')
    args = parser.parse_args(argv)
    try:
        root = private_directory(state_root or Path.home() / '.local/state/thoughtkhoral/task9')
        directory = private_directory(args.directory)
        require(directory.is_relative_to(root), 'directory is outside the private Task 9 state root')
        if args.action == 'rehearse':
            rehearse(directory)
        elif args.action == 'complete':
            complete(directory, args.attempt, args.checks_passed)
        else:
            recovered(directory, args.attempt, args.actor, args.connected)
    except (GateError, KeyError, OSError, TypeError, ValueError) as error:
        print(json.dumps({'action': args.action, 'status': 'failed', 'errorType': type(error).__name__}), file=sys.stderr)
        return 1
    print(json.dumps({'action': args.action, 'status': 'passed' if args.action == 'rehearse' else 'published'}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
