"""Compose/Podman adapter for BrowserWindow.

The packet binding supplies the read-only source/state/catalog checks and the
browser controller observations. Those checks remain deployment-specific.
"""
from copy import deepcopy
from ipaddress import ip_interface
import json
import os
from pathlib import Path
import sys
import time

from .engine import PodmanSession
from .execution import EXPIRY, write_private
from .gates import GateError, ObservationGate, check_services, observation_gate, require
from .lifecycle import Watchdog
from .packet_evidence import READY_MARKER, validate_browser_report
from .runtime import validate_render
from .window import AGENT_NS, BASE, BROKER, OPT_IN, OWNER, POSTGRES, REFERENCE, UI, WORKER

WATCHDOG_SHUTDOWN_RESERVE = 45
PROVIDER_NETWORK = 'thought-khoral-codex-provider'


class LocalAdapter(PodmanSession):
    provider_capable = False

    def __init__(self, commands, active, recovery, run_id, directory, sources, images, networks, evidence, protected_volumes=None):
        super().__init__(commands, active, recovery, run_id, images, None, sources)
        self.directory = Path(directory)
        self.evidence = evidence
        self.network_names = networks
        self.protected_volumes = protected_volumes
        self.receipt_sequence = 0

    def preflight(self, inputs):
        self.source_inputs.verify()
        folder = self.directory.stat()
        require(self.directory.is_dir() and not self.directory.is_symlink() and
                folder.st_uid == os.getuid() and folder.st_mode & 0o077 == 0 and not any(self.directory.iterdir()),
                'execution requires an empty owner-only directory')
        require(self.protected_volumes and set(self.protected_volumes) == {'thought-khoral-postgres-data'},
                'packet must bind the protected external database volume')
        internal_networks = {'thought-khoral-agent-internal', 'thought-khoral-codex-internal'}
        if not self.provider_capable:
            internal_networks.add(PROVIDER_NETWORK)
        validate_render(self.active.reviewed, self.services, internal_networks, self.protected_volumes, project=self.project)
        require(self.active.reviewed['networks'][PROVIDER_NETWORK].get('internal') is (not self.provider_capable),
                'provider network isolation does not match supervisor mode')
        validate_render(self.recovery.reviewed, {name: inputs.recovery[name]['image'] for name in BASE},
                        {'thought-khoral-agent-internal'}, self.protected_volumes, project=self.project)
        for name, image in self.services.items():
            require(inputs.active[name]['image'] == image, 'reviewed runtime binding image mismatch')
            raw = self.commands.run(['podman', 'image', 'inspect', image]).stdout
            item = json.loads(raw)[0]
            require(item['Id'].removeprefix('sha256:') == image.removeprefix('sha256:') and
                    item['Architecture'] == 'arm64' and item['Os'] == 'linux', 'local image identity or architecture mismatch')
        inventory = self.inventory()
        postgres = inventory[POSTGRES]
        require(self.evidence.pg_id == postgres['Id'], 'database probe target differs from protected inventory')
        postgres_volume = self.protected_volumes['thought-khoral-postgres-data']
        require(any(item.get('Name') == postgres_volume and item['Destination'] == '/var/lib/postgresql/data'
                    for item in postgres['Mounts']), 'reviewed database volume differs from protected inventory')
        self.evidence.preflight(self.commands, inputs.active)
        self._base_expected = inputs.recovery
        self._network_existing_id = self._network(self.network_names['existing'])['id']
        require(self._network_existing_id == self.network_names['existingId'], 'existing Codex network ID changed')
        fresh = self.active.reviewed['networks']['thought-khoral-codex-provider']
        require(fresh['name'] == self.network_names['fresh'] and fresh['ipam']['config'] == [
                {'subnet': self.network_names['freshSubnet'], 'gateway': self.network_names['freshGateway']}],
                'fresh network parameters differ from reviewed Compose data')
        probe = self.commands.run(['podman', 'network', 'exists', self.network_names['fresh']], check=False)
        require(probe.returncode == 1, 'fresh network is not absent')
        return inventory

    def freeze_execution(self, deadline):
        self.deadline = self.commands.deadline = deadline
        require(self.active.leased_services == set(OPT_IN), 'lease required for all opt-in services')
        self.evidence.verify_engine_clock(self.commands)
        self.source_inputs.verify()
        expiry = deadline.expires_utc.isoformat().replace('+00:00', 'Z')
        # The final render is produced by the packet binding with the fixed
        # deadline. Compare every field to the reviewed template before use.
        render = self.evidence.render_active(expiry, self.commands)
        self.active.freeze(render, expiry)
        self.recovery.freeze(self.evidence.render_recovery(self.commands))
        require(render['services'][WORKER]['environment'][EXPIRY] == expiry, 'wrong admission expiry')
        require(render['networks']['thought-khoral-codex-provider']['name'] == self.network_names['fresh'],
                'provider network name differs from approved render')
        for service in OPT_IN:
            require(render['services'][service].get('restart', 'no') == 'no', 'opt-in restart policy must be disabled')
        self.source_inputs.verify()

    def _network(self, name):
        data = json.loads(self.commands.run(['podman', 'network', 'inspect', name]).stdout)[0]
        internal = not (self.provider_capable and name == self.network_names['fresh'])
        require(data['internal'] is internal and data['name'] == name, 'wrong managed network identity or isolation')
        return data

    def create_internal_network(self):
        self._inputs(False)
        name = self.network_names['fresh']
        isolation = [] if self.provider_capable else ['--internal']
        self.commands.run(['podman', 'network', 'create', *isolation,
                           '--subnet', self.network_names['freshSubnet'],
                           '--gateway', self.network_names['freshGateway'], '--label',
                           f'io.podman.compose.project={self.project}', '--label',
                           f'com.docker.compose.project={self.project}', *self.network_owner_labels(), name])
        info = self._network(name)
        require(not info.get('containers') and info.get('subnets') == [
                {'subnet': self.network_names['freshSubnet'], 'gateway': self.network_names['freshGateway']}],
                'fresh network identity or subnet mismatch')
        parent = self.network_names['existing']
        return {parent: self._network_existing_id, name: info['id']}

    def network_owner_labels(self):
        return []

    def resolve_runtime(self, expected, started):
        result = deepcopy(expected)
        for spec in result.values():
            for option in ('pidMode', 'networkMode'):
                value = spec[option]
                if value.startswith('attempt:'):
                    spec[option] = 'container:' + started[value.removeprefix('attempt:')]
        return result

    def wait_running(self, name, identifier, health):
        cutoff = self.deadline.clock() + self.deadline.timeout(50, shutdown=self.shutdown)
        while self.deadline.clock() < cutoff:
            item = self.inspect(identifier)
            try:
                check_services({name: item}, {name: health})
            except GateError:
                time.sleep(min(0.5, max(0, cutoff - self.deadline.clock())))
            else:
                return
        raise TimeoutError('service readiness deadline reached')

    def inspect_isolation(self, identifier):
        item = self.inspect(identifier)
        self._attempt_owned(OWNER, item)
        require(item['Id'] == identifier, 'namespace owner differs from captured container')
        host = item['HostConfig']
        require(not host.get('PortBindings') and host['NetworkMode'] != 'host' and host['PidMode'] != 'host',
                'provider namespace has published ports or host bindings')
        attachments = {}
        for name, endpoint in item['NetworkSettings']['Networks'].items():
            network = self._network(name)
            require(endpoint['NetworkID'] == network['id'] and not endpoint['GlobalIPv6Address'],
                    'unexpected network identity or global IPv6 endpoint')
            address = f"{endpoint['IPAddress']}/{endpoint['IPPrefixLen']}"
            cidr = str(ip_interface(address).network)
            gateways = [subnet['gateway'] for subnet in network['subnets'] if subnet['subnet'] == cidr]
            require(len(gateways) == 1, 'unexpected engine bridge subnet')
            attachments[name] = {'id': network['id'], 'internal': network['internal'], 'mac': endpoint['MacAddress'],
                                 'gateway': endpoint['Gateway'] or endpoint['IPv6Gateway'],
                                 'bridgeGateway': gateways[0], 'address': address}
        routes = Path(__file__).with_name('routes.py').read_bytes()
        base = ['podman', 'exec', identifier]
        args = ['lo', 'eth0', 'eth1']
        if self.provider_capable:
            provider = attachments[self.network_names['fresh']]
            args.extend(['--provider-default', provider['mac'], self.network_names['freshGateway']])
        raw = self.commands.run(['podman', 'exec', '-i', identifier, 'python3', '-', *args], data=routes).stdout
        resolver = self.commands.run([*base, 'cat', '/etc/resolv.conf']).stdout.decode()
        dns = [line.split()[1] for line in resolver.splitlines() if line.startswith('nameserver ')]
        rules = {family: self.commands.run([*base, cmd, '-S']).stdout.decode()
                 for family, cmd in [('ipv4', 'iptables'), ('ipv6', 'ip6tables')]}
        return json.loads(raw), attachments, dns, rules

    def retain_isolation_sample(self, snapshot, attachments):
        self.receipt_sequence += 1
        data = json.dumps({'namespace':snapshot, 'attachments':attachments}, sort_keys=True).encode()
        write_private(self.directory / f'isolation-{self.receipt_sequence:04d}.private.json', data)

    def isolation_identity(self, snapshot, attachments):
        stable = deepcopy(snapshot)
        for section, cache_type in (('addresses', 6), ('routesAllTables', 12)):
            for entry in stable[section]:
                entry['attributes'] = sorted((attr for attr in entry['attributes'] if attr['type'] != cache_type),
                                             key=lambda attr: attr['type'])
            stable[section].sort(key=lambda entry: json.dumps(entry, sort_keys=True))
        return stable, attachments

    def read_catalog_and_defaults(self, actor):
        require(actor in {'alice', 'bob'}, 'unexpected fixture identity')
        return self.evidence.read_catalog_and_defaults(actor, self.commands)

    def check_database_zero(self):
        return self.evidence.check_database_zero(self.commands, shutdown=self.shutdown)

    def check_quiescence(self, *, shutdown):
        self.check_database_zero()
        self.evidence.check_worker_and_mediator_quiescence(self.commands, shutdown=shutdown)

    def arm_watchdog(self, deadline, services):
        require(tuple(services) == OPT_IN, 'watchdog opt-in scope mismatch')
        self.watchdog = Watchdog([sys.executable, '-m', 'scripts.task9_browser.stop_attempt',
                                 self.run_id, str(self.directory.resolve()), str(deadline.end), self.project],
                                 environment=self.commands.environment)
        # Allow ordinary recovery to start at the work cutoff. If it stalls,
        # the independent stop process still gets a separate deadline budget.
        delay = deadline.timeout(deadline.seconds, shutdown=True, reserve=WATCHDOG_SHUTDOWN_RESERVE)
        self.watchdog.start(delay=delay, timeout=25)

    def disarm_watchdog(self):
        self.watchdog.disarm()

    def set_ready(self, ready):
        if ready:
            require(self.watchdog.process.poll() is None, 'shutdown watchdog already inactive')
            self.evidence.mark_ready(self.run_id, self.deadline)
        else:
            (self.directory / READY_MARKER).unlink(missing_ok=True)

    def observe(self, sample, deadline):
        next_sample = deadline.clock() + 15
        while True:
            deadline.timeout(1)
            if deadline.clock() >= next_sample:
                sample()
                next_sample = deadline.clock() + 15
            with observation_gate(ObservationGate.BROWSER_REPORT_READ):
                observations = self.evidence.browser_observations(self.run_id)
            if observations is not None:
                break
            time.sleep(deadline.timeout(0.5))
        with observation_gate(ObservationGate.BROWSER_REPORT_VALIDATION):
            return validate_browser_report(observations, self.run_id)

    def begin_shutdown(self, deadline):
        self.shutdown = True
        self.commands.deadline = deadline

    def restore_base(self, services):
        require(tuple(services) == BASE, 'unexpected original base scope')
        restored = {}
        for name in (BROKER, AGENT_NS, REFERENCE, UI):
            identifier = self.create(name, timeout_seconds=None, recovery=True)
            bindings = self.resolve_runtime({name:self._base_expected[name]}, restored)[name]
            self.start_exact(name, identifier, latest_start=None, timeout_seconds=None, bindings=bindings, recovery=True)
            self.wait_running(name, identifier, self._base_expected[name]['healthcheck'])
            restored[name] = identifier
        return restored

    def verify_opt_ins_stopped(self):
        items = self.inventory()
        require(all(not items[name]['State']['Running'] for name in OPT_IN if name in items), 'opt-in shutdown incomplete')
        return items

    def verify_restored_browser(self):
        require(self.evidence.verify_restored_browser(
            self.run_id, self.deadline, shutdown_reserve=WATCHDOG_SHUTDOWN_RESERVE) is True,
                'browser/WebSocket recovery has not been verified')
