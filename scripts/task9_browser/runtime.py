"""Checks at the boundary between reviewed inputs and a running local stack."""
import ipaddress
import re
import struct

from .gates import check_services, require
from .routes import validate_routes


BASE_PROJECT = 'thought-khoral'
FIXTURE_PROJECT = 'thought-khoral-task9-fixture'


def image_id(value):
    return value.removeprefix('sha256:')


def _ports_are_loopback(ports):
    for entry in ports:
        host = entry.get('host_ip', '') if isinstance(entry, dict) else entry.rsplit(':', 2)[0]
        try:
            if not ipaddress.ip_address(host.strip('[]')).is_loopback:
                return False
        except ValueError:
            return False
    return True


def validate_render(render, images, internal_networks, external_volumes, *, project=BASE_PROJECT):
    require(project in {BASE_PROJECT, FIXTURE_PROJECT} and render['name'] == project,
            'unexpected Compose project')
    services = render['services']
    require(services.keys() == images.keys(), 'unexpected service inventory')
    for name, image in images.items():
        service = services[name]
        require(re.fullmatch(r'sha256:[0-9a-f]{64}', image) and service['image'] == image, f'{name}: unreviewed image')
        require(service.get('read_only') is True and not service.get('privileged'), f'{name}: unsafe root or privilege')
        require(service.get('network_mode') != 'host' and service.get('pid') != 'host', f'{name}: host namespace')
        require(_ports_are_loopback(service.get('ports', [])), f'{name}: non-loopback port')
    for name in internal_networks:
        require(render['networks'][name].get('internal') is True, 'reviewed internal network lost isolation')
    for name, actual_name in external_volumes.items():
        volume = render['volumes'][name]
        require(volume.get('external') is True and volume.get('name') == actual_name, 'protected volume binding changed')


def ipv6_addresses_ready(snapshot):
    # Linux IFA_FLAGS is a native-endian uint32 on our local netlink wire.
    ready = True
    for address in snapshot['addresses']:
        if address.get('family') != 10:
            continue
        attributes = [item['value'] for item in address['attributes'] if item['type'] == 8]
        require(len(attributes) == 1 and re.fullmatch(r'[0-9a-f]{8}', attributes[0]),
                'IPv6 address flags unavailable')
        flags, = struct.unpack('=I', bytes.fromhex(attributes[0]))
        require(not flags & 0x08, 'IPv6 duplicate address detection failed')
        ready = ready and not flags & 0x40
    return ready


def _mounts(items):
    keys = ('Type', 'Name', 'Source', 'Destination', 'RW', 'Propagation', 'Driver', 'Mode')
    mounts = [tuple(item.get(key) for key in keys) for item in items]
    return tuple(sorted(mounts, key=lambda item: item[3]))


def verify_bindings(name, item, spec):
    require(image_id(item['Image']) == image_id(spec['image']), f'{name}: runtime image mismatch')
    host = item['HostConfig']
    require(host['ReadonlyRootfs'] is True, f'{name}: root is writable')
    require(host['NetworkMode'] == spec['networkMode'] and host['PidMode'] == spec['pidMode'], f'{name}: namespace mismatch')
    require((host.get('PortBindings') or {}) == spec['ports'], f'{name}: port bindings changed')
    require(_mounts(item['Mounts']) == _mounts(spec['mounts']), f'{name}: mount bindings changed')


def verify_inventory(inventory, expected, *, baseline=None, protected=None):
    check_services(inventory, {name: spec['healthcheck'] for name, spec in expected.items()})
    fingerprint = {}
    for name, item in inventory.items():
        verify_bindings(name, item, expected[name])
        fingerprint[name] = (item['Id'], item['State']['StartedAt'], _mounts(item['Mounts']))
    if baseline is not None:
        require(fingerprint == baseline, 'service identity, start time or mounts changed during observation')
    if protected is not None:
        for name, initial in protected.items():
            require(fingerprint[name] == initial, f'{name}: protected container changed')
    return fingerprint


def verify_namespace(snapshot, attachments, dns_servers, expected_network_ids, *, provider_network=None):
    """Bind the in-namespace observations to the engine's exact network endpoints."""
    require(len(attachments) == 2 and {name: item['id'] for name, item in attachments.items()} == expected_network_ids,
            'provider namespace attachments differ from the reviewed networks')
    endpoints = {}
    require(provider_network is None or provider_network in attachments, 'missing reviewed provider network')
    for name, attachment in attachments.items():
        require(attachment['internal'] is (name != provider_network), 'unexpected network isolation')
        mac = attachment['mac'].lower()
        require(mac and mac not in endpoints, 'duplicate or missing network endpoint')
        address = ipaddress.ip_interface(attachment['address'])
        gateway = attachment['gateway']
        if gateway:
            # Podman also reports the internal DNS bridge IP as Gateway. The
            # actual namespace dump is the authority on kernel forwarding.
            require(gateway == attachment.get('bridgeGateway') and ipaddress.ip_address(gateway) in address.network,
                    'unreviewed bridge gateway metadata')
            require('routesAllTables' in snapshot, 'kernel route dump required for bridge metadata')
        endpoints[mac] = address
    if provider_network is None:
        for route in snapshot.get('routesAllTables', []):
            require(not (route['type'] == 1 and route['destinationPrefixLength'] == 0) and
                    not {attr['type'] for attr in route['attributes']} & {5, 9, 18, 21, 22, 30},
                    'kernel has a default or indirect route')
    nonloopback = [info for name, info in snapshot['interfaces'].items() if name != 'lo']
    active = {info['address'].lower(): int(info['ifindex']) for info in nonloopback}
    loopback_id = int(snapshot['interfaces']['lo']['ifindex'])
    for entry in snapshot['addresses']:
        if entry['index'] == loopback_id:
            for attr in entry['attributes']:
                if attr['type'] in (1, 2):
                    address = ipaddress.ip_address(bytes.fromhex(attr['value']))
                    subnet = ipaddress.ip_network((address, entry['prefix']), strict=False)
                    expected = ipaddress.ip_network('127.0.0.0/8' if address.version == 4 else '::1/128')
                    require(subnet.subnet_of(expected), 'unexpected loopback subnet')
    require(active.keys() == endpoints.keys() and len(active) == len(nonloopback) == 2, 'actual interface identities differ from engine attachments')
    if provider_network is not None:
        provider = attachments[provider_network]
        require(provider['gateway'] == provider['bridgeGateway'] and bool(provider['gateway']), 'provider gateway mismatch')
        validate_routes(snapshot['routesAllTables'], set(active.values()) | {loopback_id},
                        provider_default=(active[provider['mac'].lower()], provider['gateway']))
    networks = []
    for mac, address in endpoints.items():
        observed = set()
        for entry in snapshot['addresses']:
            if entry['index'] != active[mac]:
                continue
            for attr in entry['attributes']:
                if attr['type'] in (1, 2):
                    observed.add(ipaddress.ip_interface((ipaddress.ip_address(bytes.fromhex(attr['value'])), entry['prefix'])))
        require(address in observed, 'actual address differs from engine endpoint')
        require(all(a == address or a.version == 6 and a.network.subnet_of(ipaddress.ip_network('fe80::/10')) for a in observed), 'unexpected interface address')
        networks.append(address.network)
    require(not snapshot['forwarding']['ipv4'] and not snapshot['forwarding']['ipv6'], 'namespace can forward traffic')
    for value in dns_servers:
        ip = ipaddress.ip_address(value)
        require(any(ip.version == net.version and ip in net for net in networks), 'resolver outside internal subnet')
