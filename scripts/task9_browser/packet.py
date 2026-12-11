"""Validate, bind and supervise one approved local no-turn execution packet."""
import argparse
from dataclasses import asdict
import fcntl
import hmac
import json
import os
from pathlib import Path
import re
import stat
import sys

from .adapter import LocalAdapter
from .execution import BoundedCommands, ComposeSnapshot, write_private
from .gates import FrozenInputs, digest, require
from .lifecycle import Deadline, supervise, termination_signals
from .packet_evidence import PacketEvidence, read_private_bytes, read_private_json
from .window import BASE, OPT_IN, OWNER, WORKER, BrowserWindow, WindowInputs


def read_reviewed_packet(path, sha):
    raw = read_private_bytes(path)
    require(re.fullmatch(r'[a-f0-9]{64}', sha) and hmac.compare_digest(digest(raw), sha),
            'operator packet does not match the reviewed digest')
    return json.loads(raw)


def validate_authority(packet, *, activate):
    require(packet['kind'] == 'task9-browser-packet-v3' and packet['scope'] == 'provider-isolated-no-turn' and
            packet['providerCallsApproved'] is False and packet['toolProbesApproved'] is False,
            'operator packet has unexpected procedure scope')
    require(type(packet['activationApproved']) is bool and (not activate or packet['activationApproved']),
            'activation approval missing')


def build_window(packet, *, evidence_type=PacketEvidence, adapter_type=LocalAdapter, window_type=BrowserWindow):
    directory = Path(packet['runDirectory'])
    require(directory.is_absolute(), 'absolute run directory required')
    sources = {Path(path): head for path, head in packet['sources'].items()}
    require(all(path.is_absolute() for path in sources), 'source paths must be absolute')
    fingerprints = tuple((Path(path), digest) for path, digest in packet['fileSha256'].items())
    require(fingerprints and all(path.is_absolute() for path, _ in fingerprints), 'reviewed inputs must be absolute')
    frozen = FrozenInputs(fingerprints)
    frozen.verify()
    environment_path = Path(packet['environmentFile'])
    require(environment_path in dict(fingerprints), 'operator environment file must be reviewed')
    extras = read_private_json(environment_path)
    require(all(key.startswith(('THOUGHT_KHORAL_', 'TASK9_')) and isinstance(value, str)
                for key, value in extras.items()), 'operator environment may supply only project input variables')
    for suffix in ('PROVIDER_KEY_FILE', 'INVOCATION_KEY_FILE', 'CATALOG_BRIDGE_KEY_FILE'):
        secret = Path(extras['THOUGHT_KHORAL_CODEX_' + suffix])
        mode = secret.stat()
        require(secret in dict(fingerprints) and stat.S_ISREG(mode.st_mode) and not secret.is_symlink() and
                mode.st_uid == os.getuid() and
                mode.st_mode & 0o077 == 0, 'private credential file must be owned and pinned')
    require({name for name in packet['images']} == set(BASE) | set(OPT_IN), 'packet requires exact service inventory')
    require(packet['probeImage'] == packet['images'][OWNER], 'probe image must be the reviewed namespace image')
    active = ComposeSnapshot(packet['activeRender'], directory/'executing.compose.json', WORKER, leased_services=OPT_IN)
    recovery = ComposeSnapshot(packet['recoveryRender'], directory/'recovery.compose.json')
    # Retain the connection settings selected by the current operator, while
    # keeping saved application credentials out of the child environment.
    host_keys = {'PATH', 'HOME', 'USER', 'LOGNAME', 'TMPDIR', 'LANG', 'TERM', 'SSH_AUTH_SOCK',
                 'CONTAINER_HOST', 'CONTAINER_CONNECTION', 'CONTAINER_SSHKEY', 'XDG_CONFIG_HOME', 'XDG_RUNTIME_DIR'}
    environment = {key:value for key,value in os.environ.items() if key in host_keys}
    environment.update(extras)
    environment['PYTHONDONTWRITEBYTECODE'] = '1'
    binding = evidence_type(directory=directory, sources=sources, platform=packet['platformSource'],
              pg_id=packet['protectedPostgresId'], probe_image=packet['probeImage'], state_volume=packet['stateVolume'],
              active_snapshot=active, recovery_render=packet['recoveryRender'], fixture_passwords=packet['fixturePasswords'])
    local = adapter_type(BoundedCommands(environment=environment), active, recovery,
                         packet['runId'], directory, frozen, packet['images'], packet['networks'], binding,
                         protected_volumes=packet['protectedVolumes'])
    inputs = WindowInputs(packet['runtimeBindings']['active'], packet['runtimeBindings']['recovery'],
                          packet['dependencies'], packet['firewallSha256'])
    return window_type(local, inputs)


def run_packet(argv, *, validator, builder, description, provider_calls):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('packet', type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--activate', action='store_true', help='execute the reviewed window')
    args = parser.parse_args(argv)
    stage = 'packet'
    try:
        packet = read_reviewed_packet(args.packet, args.sha256)
        validator(packet, activate=args.activate)
        window = builder(packet, args.sha256)
        stage = 'operator-lock'
        state_root = (Path.home()/'.local/state/thoughtkhoral/task9').resolve(strict=True)
        root_mode = state_root.stat()
        lock_path = state_root/'browser-operator.lock'
        require(Path(packet['operatorLock']) == lock_path and
                args.packet.resolve().is_relative_to(state_root) and
                window.adapter.directory.resolve().is_relative_to(state_root) and
                root_mode.st_uid == os.getuid() and root_mode.st_mode & 0o077 == 0,
                'packet and operator lock must use the private Task 9 state root')
        fd = os.open(lock_path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
        with os.fdopen(fd, 'a') as lock:
            mode = os.fstat(lock.fileno())
            require(stat.S_ISREG(mode.st_mode) and mode.st_uid == os.getuid() and mode.st_mode & 0o077 == 0,
                    'operator lock file must be owner-only')
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if not args.activate:
                stage = 'preflight'
                window.preflight()
                window.adapter.active.bound_render('2030-01-01T01:00:00Z')
                print(json.dumps({'status':'preflight-passed', 'activationPerformed':False}))
                return 0
            stage = 'supervise'
            with termination_signals():
                result = supervise(window, lambda: Deadline(3600, 600))
            receipt = {**asdict(result), 'packetSha256': args.sha256, 'attempt':packet['runId'],
                       'providerCallsApproved':provider_calls, 'toolProbesApproved':False,
                       'baseRecoveryVerified':window.recovery_verified and 'base' not in result.recovery_errors,
                       'exitCode':result.exit_code}
            write_private(Path(packet['runDirectory'])/'execution-receipt.private.json', json.dumps(receipt).encode())
            print(json.dumps({'status':result.phase, 'failure':result.failure, 'failureGate':result.failure_gate,
                              'recoveryGates':result.recovery_gates, 'exitCode':result.exit_code}))
            return result.exit_code
    except (Exception, KeyboardInterrupt) as error:
        print(json.dumps({'status':'failed', 'stage':stage, 'errorType':type(error).__name__}), file=sys.stderr)
        return 1


def main(argv=None):
    return run_packet(argv, validator=validate_authority, builder=lambda packet, _: build_window(packet),
                      description=__doc__, provider_calls=False)


if __name__ == '__main__':
    sys.exit(main())
