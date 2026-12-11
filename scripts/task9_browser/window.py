"""Concrete startup, observation and recovery sequencing for the reviewed stack.

The deployment adapter supplies engine I/O and browser observations. The same
sequencing runs with a disposable fixture adapter in the offline lifecycle tests.
"""
from dataclasses import dataclass
from datetime import timedelta
import time

from .execution import engine_runtime_limit
from .gates import GateError, ObservationGate, catalog_ready, observation_gate, remove_owned, require, validate_firewall
from .runtime import ipv6_addresses_ready, verify_inventory, verify_namespace

PROJECT = 'thought-khoral-'
POSTGRES, KEYCLOAK, MEMORY, BROKER, UI, REFERENCE, AGENT_NS, MEDIATOR, OWNER, PROXY, WORKER = (
    PROJECT + suffix for suffix in ('postgres', 'keycloak', 'memory-engine', 'room-gateway',
                                     'workspace-ui', 'reference-agent', 'agent-egress', 'agent-gateway',
                                     'codex-egress', 'codex-provider-proxy', 'codex-agent')
)
PROTECTED = {POSTGRES, KEYCLOAK, MEMORY}
OPT_IN = (MEDIATOR, WORKER, PROXY, OWNER)
BASE = (POSTGRES, KEYCLOAK, MEMORY, BROKER, AGENT_NS, REFERENCE, UI)
ATTEMPT_ORDER = (OWNER, PROXY, WORKER, BROKER, AGENT_NS, REFERENCE, MEDIATOR, UI)
FIXTURE_ROOM = '09301130-2026-4000-8000-000000000001'
CODEX_AGENT = '74686f75-6768-746b-686f-72616c000004'
EFFORTS = {'effort-' + level for level in ('low', 'medium', 'high', 'xhigh', 'max', 'ultra')}


@dataclass(frozen=True)
class WindowInputs:
    active: dict
    recovery: dict
    dependencies: dict
    firewall_sha256: dict


class BrowserWindow:
    def __init__(self, adapter, inputs):
        self.adapter = adapter
        self.inputs = inputs
        self.original = None
        self.started = {}
        self.authorized = {}
        self.runtime_baseline = None
        self.isolation_baseline = None
        self.recovery_verified = False
        self.stop_errors = {}
        self.engine_limits = {}
        self.mutation_started = False
        self.recovery_recreate = False
        self.restored = {}

    def preflight(self):
        items = self.adapter.preflight(self.inputs)
        self.original_expected = self.adapter.resolve_runtime(self.initial_bindings(items), {name: items[name]['Id'] for name in BASE})
        self.original = verify_inventory({name: items[name] for name in BASE}, self.original_expected)
        require(all(not items[name]['State']['Running'] for name in OPT_IN if name in items), 'opt-in services running in preflight')
        self.authorized = {name: item['Id'] for name, item in items.items() if name not in PROTECTED}
        self.adapter.check_quiescence(shutdown=False)

    def initial_bindings(self, items):
        return self.inputs.recovery

    def arm_watchdog(self, deadline):
        self.adapter.arm_watchdog(deadline, OPT_IN)

    def start(self, deadline):
        self.adapter.freeze_execution(deadline)
        items = self.adapter.inventory()
        require({name: item['Id'] for name, item in items.items() if name not in PROTECTED} == self.authorized,
                'owned inventory changed since preflight')
        verify_inventory({name: items[name] for name in BASE}, self.original_expected, baseline=self.original)
        self.mutation_started = True
        errors = remove_owned(self.inputs.dependencies, {name: items[name] for name in self.authorized},
                              self.adapter.stop, self.adapter.remove)
        require(not errors, 'could not remove old owned dependents')
        self.authorized.clear()
        self.network_ids = self.adapter.create_internal_network()
        for name in ATTEMPT_ORDER:
            seconds, latest_start = engine_runtime_limit(deadline, 45) if name in OPT_IN else (None, None)
            identifier = self.adapter.create(name, timeout_seconds=seconds, recovery=False)
            self.authorized[name] = identifier
            if name in {PROXY, WORKER, AGENT_NS, MEDIATOR}:
                require(self._isolation(self.started[OWNER]) == self.isolation_baseline,
                        'provider namespace changed before dependent start')
            bindings = self.adapter.resolve_runtime({name: self.inputs.active[name]}, self.started)[name]
            self.adapter.start_exact(name, identifier, latest_start=latest_start,
                                     timeout_seconds=seconds, bindings=bindings)
            if seconds is not None:
                self.engine_limits[name] = seconds
            self.started[name] = identifier
            self.adapter.wait_running(name, identifier, self.inputs.active[name]['healthcheck'])
            if name == OWNER:
                self.isolation_baseline = self._wait_for_isolation_baseline(identifier, deadline)
            if name in {PROXY, WORKER, AGENT_NS}:
                require(self._isolation(self.started[OWNER]) == self.isolation_baseline,
                        'provider namespace changed during startup')

    def _wait_for_isolation_baseline(self, identifier, deadline):
        cutoff = deadline.clock() + deadline.timeout(10)
        while deadline.clock() < cutoff:
            sample = self._isolation(identifier, allow_tentative=True)
            if sample is not None:
                return sample
            remaining = cutoff - deadline.clock()
            if remaining > 0:
                time.sleep(min(.1, remaining))
        raise TimeoutError('IPv6 duplicate address detection did not settle')

    def _isolation(self, identifier, *, allow_tentative=False):
        snapshot, attachments, dns_servers, rules = self.adapter.inspect_isolation(identifier)
        self.verify_network(snapshot, attachments, dns_servers)
        require(rules.keys() == self.inputs.firewall_sha256.keys() == {'ipv4', 'ipv6'}, 'missing firewall family')
        for family, output in rules.items():
            validate_firewall(output, self.inputs.firewall_sha256[family])
        # Actual addresses, routes, rules and interfaces are compared, without
        # variable address lifetimes or route counters in the stable identity.
        self.adapter.retain_isolation_sample(snapshot, attachments)
        if not ipv6_addresses_ready(snapshot):
            require(allow_tentative, 'IPv6 address became tentative after baseline')
            return None
        return self.adapter.isolation_identity(snapshot, attachments)

    def verify_network(self, snapshot, attachments, dns_servers):
        verify_namespace(snapshot, attachments, dns_servers, self.network_ids)

    def sample(self, deadline):
        with observation_gate(ObservationGate.INVENTORY):
            inventory = self.adapter.inventory()
        with observation_gate(ObservationGate.BINDINGS):
            protected = {name: self.original[name] for name in PROTECTED}
            expected = self.adapter.resolve_runtime(self.inputs.active, self.started)
            baseline = verify_inventory(inventory, expected, baseline=self.runtime_baseline, protected=protected)
            for name, identifier in self.started.items():
                require(inventory[name]['Id'] == identifier, 'started container was replaced')
            for name, seconds in self.engine_limits.items():
                require(inventory[name]['Config']['Timeout'] == seconds, 'engine timeout changed')
        with observation_gate(ObservationGate.ISOLATION):
            require(self._isolation(self.started[OWNER]) == self.isolation_baseline, 'namespace or isolation drift')
        self.sample_application()
        self.runtime_baseline = baseline

    def sample_application(self):
        for actor, read_gate, validation_gate in (
            ('alice', ObservationGate.ALICE_CATALOG_READ, ObservationGate.ALICE_CATALOG_VALIDATION),
            ('bob', ObservationGate.BOB_CATALOG_READ, ObservationGate.BOB_CATALOG_VALIDATION),
        ):
            with observation_gate(read_gate):
                models, defaults = self.adapter.read_catalog_and_defaults(actor)
            with observation_gate(validation_gate):
                catalog_ready(models, defaults, {'gpt-6.1-sol': EFFORTS}, 'gpt-6.1-sol', 'effort-medium',
                              room=FIXTURE_ROOM, agent=CODEX_AGENT)
        self.adapter.check_database_zero()

    def set_ready(self, ready):
        self.adapter.set_ready(ready)

    def observe(self, deadline):
        return self.adapter.observe(lambda: self.sample(deadline), deadline)

    def shutdown(self, deadline, restore_original):
        if not self.mutation_started:
            return
        self.adapter.begin_shutdown(deadline)
        for name in OPT_IN:
            try:
                self.adapter.stop_attempt_service(name, self.authorized.get(name))
            except (Exception, KeyboardInterrupt) as error:
                self.stop_errors[name] = type(error).__name__
        if restore_original or self.stop_errors:
            self.recovery_recreate = True
            items = self.adapter.recovery_inventory(self.authorized)
            errors = remove_owned(self.inputs.dependencies, items, self.adapter.stop, self.adapter.remove)
            if errors:
                raise GateError('owned cleanup incomplete; inspect exact dependent IDs before manual recovery')
            self.restored = self.adapter.restore_base(BASE)
        if self.stop_errors:
            raise GateError('one or more opt-in stop attempts failed')

    def verify_base(self, deadline):
        if not self.mutation_started:
            return
        inventory = self.adapter.verify_opt_ins_stopped()
        if self.recovery_recreate:
            expected = self.adapter.resolve_runtime(self.inputs.recovery, self.restored)
        else:
            expected = self.adapter.resolve_runtime({name: self.inputs.active[name] for name in BASE}, self.started)
        verify_inventory({name: inventory[name] for name in BASE}, expected,
                         protected={name: self.original[name] for name in PROTECTED})
        self.check_recovery_work()
        self.adapter.verify_restored_browser()
        self.recovery_verified = True

    def check_recovery_work(self):
        self.adapter.check_quiescence(shutdown=True)

    def disarm_watchdog(self):
        self.adapter.disarm_watchdog()
