"""Independent validation of supervisor evidence and exact-ID cleanup."""
from contextlib import contextmanager
from dataclasses import dataclass
from enum import Enum
import hashlib
import hmac
from pathlib import Path


class GateError(RuntimeError):
    pass


class ObservationGate(str, Enum):
    INVENTORY = 'runtime-inventory'
    BINDINGS = 'runtime-bindings'
    ISOLATION = 'namespace-isolation'
    ALICE_CATALOG_READ = 'catalog-alice-read'
    ALICE_CATALOG_VALIDATION = 'catalog-alice-validation'
    BOB_CATALOG_READ = 'catalog-bob-read'
    BOB_CATALOG_VALIDATION = 'catalog-bob-validation'
    DATABASE_COMMAND = 'database-probe-command'
    DATABASE_RESPONSE = 'database-probe-response'
    DATABASE_ZERO = 'database-zero-work'
    BROWSER_REPORT_READ = 'browser-report-read'
    BROWSER_REPORT_VALIDATION = 'browser-report-validation'


class ObservationFailure(GateError):
    def __init__(self, gate, error_type):
        super().__init__(gate.value)
        self.gate = gate
        self.error_type = error_type


@contextmanager
def observation_gate(gate):
    try:
        yield
    except Exception as error:
        raise ObservationFailure(gate, type(error).__name__) from error


def require(condition, message):
    if not condition:
        raise GateError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class FrozenInputs:
    fingerprints: tuple

    @classmethod
    def capture(cls, paths):
        return cls(tuple((Path(path), digest(Path(path).read_bytes())) for path in paths))

    def verify(self):
        for path, expected in self.fingerprints:
            require(hmac.compare_digest(digest(path.read_bytes()), expected), 'reviewed execution input changed')


def check_services(inventory, configured_healthchecks):
    require(inventory.keys() == configured_healthchecks.keys(), 'service inventory mismatch')
    for name, expects_healthcheck in configured_healthchecks.items():
        item = inventory[name]
        test = (item['Config'].get('Healthcheck') or {}).get('Test') or []
        require(bool(test and test[0] != 'NONE') == expects_healthcheck, f'{name}: healthcheck configuration changed')
        state = item['State']
        require(state['Running'] is True and not state.get('Restarting'), f'{name}: process not running')
        if expects_healthcheck:
            require(state.get('Health', {}).get('Status') == 'healthy', f'{name}: configured healthcheck failed')


def catalog_ready(models, defaults, admitted, default_model, default_effort, *,
                  catalog_revision=None, room=None, agent=None):
    for status, content_type, cache_control, _ in (models, defaults):
        require(status == 200 and content_type.split(';', 1)[0] == 'application/json', 'catalog/defaults request failed')
        require('no-store' in {part.strip().lower() for part in cache_control.split(',')}, 'catalog/defaults response can be cached')
    catalog = models[3]
    if room is not None and agent is not None:
        projection = defaults[3]
        require(projection['roomId'] == room and projection['agentId'] == agent,
                'defaults projection has unexpected room or agent identity')
        require(all(body.get('profileVersion') == 'thought-khoral.agent-conversation.v1'
                    for body in (catalog, projection)), 'unexpected conversation profile')
    options = catalog.get('data', [])
    observed_ids = [option['id'] for option in options]
    require(len(observed_ids) == len(admitted) and set(observed_ids) == admitted.keys()
            and not catalog.get('nextCursor'), 'admitted model mismatch')
    for option in options:
        expected = admitted[option['id']]
        actual = [effort['id'] for effort in option['supportedReasoningEfforts']]
        require(set(actual) == expected and len(actual) == len(expected), 'admitted efforts mismatch')
    pair = defaults[3]['selectedSettings']
    revision = catalog.get('catalogRevision')
    require(bool(revision) and (catalog_revision is None or revision == catalog_revision), 'catalog revision mismatch')
    require(default_effort in admitted.get(default_model, ())
            and pair == {'model': default_model, 'reasoningEffort': default_effort, 'catalogRevision': revision},
            'default pair mismatch')


def remove_owned(dependencies, inventory, stop, remove):
    """Operate only on captured IDs. Dependent failures cannot skip other branches."""
    pending = {name: set(dependencies[name]) & inventory.keys() for name in inventory}
    order = []
    while pending:
        parents = set().union(*pending.values())
        leaves = sorted(pending.keys() - parents)
        require(leaves, 'container dependency cycle')
        order.extend(leaves)
        for name in leaves:
            pending.pop(name)
    errors = {}
    for name in order:
        item = inventory[name]
        try:
            if item['State']['Running']:
                stop(item['Id'])
            remove(item['Id'])
        except (Exception, KeyboardInterrupt) as error:
            errors[name] = type(error).__name__
    return errors


def validate_firewall(rules, approved_sha256):
    """Match a full reviewed rule list, including an allowed DNS order variant."""
    approved = [approved_sha256] if isinstance(approved_sha256, str) else approved_sha256
    actual = digest(rules.encode())
    require(isinstance(approved, list) and any(hmac.compare_digest(actual, pin) for pin in approved),
            'effective filter policy differs from reviewed rules')
    lines = rules.splitlines()
    chain = 'THOUGHT_CODEX_EGRESS'
    ordinary = {'-P INPUT ACCEPT', '-P OUTPUT ACCEPT', '-P FORWARD ACCEPT'}
    require(len(lines) >= 6 and set(lines[:3]) == ordinary, 'unexpected built-in filter policy')
    require(lines[3:5] == [f'-N {chain}', f'-A OUTPUT -j {chain}'], 'unexpected filter chain or jump order')
    require(all(line.startswith(f'-A {chain} ') for line in lines[5:]), 'unexpected filter rule outside reviewed chain')
    require(lines[-1].startswith(f'-A {chain} -j REJECT'), 'missing terminal reject')
