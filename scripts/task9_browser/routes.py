"""Inspect and validate Linux namespace routes without an `ip` dependency."""
import ipaddress
import json
from pathlib import Path
import socket
import struct

HEADER = struct.Struct('=IHHII')
ROUTE = struct.Struct('=BBBBBBBBI')
IPV4, IPV6 = 2, 10  # Linux addresses on the netlink wire.


def decode_dump(packets, expected_kind=None):
    records = []
    for data, flags, sender in packets:
        if not data or flags & (socket.MSG_TRUNC | socket.MSG_CTRUNC) or sender != (0, 0):
            raise ValueError('truncated or untrusted netlink datagram')
        offset = 0
        while offset < len(data):
            if len(data) - offset < HEADER.size:
                raise ValueError('truncated netlink header')
            size, kind, flags, sequence, _ = HEADER.unpack_from(data, offset)
            end = offset + size
            aligned = offset + ((size + 3) & ~3)
            if size < HEADER.size or end > len(data) or aligned > len(data) or sequence != 1 or flags & 0x10:
                raise ValueError('invalid or interrupted netlink dump')
            body = data[offset + HEADER.size:end]
            if kind == 3:  # NLMSG_DONE can contain a signed kernel error.
                if body != bytes(4) or aligned != len(data):
                    raise ValueError('invalid or failed netlink completion')
                return records
            if kind in (1, 2, 4) or (expected_kind is not None and kind != expected_kind):
                raise ValueError('unexpected or failed netlink message')
            records.append(body)
            offset = aligned
    raise ValueError('netlink dump never completed')


def dump(request_kind, response_kind, payload):
    with socket.socket(socket.AF_NETLINK, socket.SOCK_RAW, socket.NETLINK_ROUTE) as channel:
        channel.settimeout(3)
        request = HEADER.pack(HEADER.size + len(payload), request_kind, 0x301, 1, 0) + payload
        channel.sendto(request, (0, 0))
        def packets():
            while True:
                data, _, flags, sender = channel.recvmsg(65536)
                yield data, flags, sender
        return decode_dump(packets(), response_kind)


def attributes(data):
    result = []
    offset = 0
    while offset < len(data):
        if len(data) - offset < 4:
            raise ValueError('truncated netlink attribute')
        size, kind = struct.unpack_from('=HH', data, offset)
        aligned = offset + ((size + 3) & ~3)
        if size < 4 or aligned > len(data):
            raise ValueError('invalid netlink attribute length')
        result.append({'type': kind, 'value': data[offset + 4:offset + size].hex()})
        offset = aligned
    return result


def _unique_attrs(items):
    result = {item['type']: bytes.fromhex(item['value']) for item in items}
    if len(result) != len(items):
        raise ValueError('duplicate netlink attributes')
    return result


def _u32(data):
    return struct.unpack('=I', data)[0]


def validate_routes(routes, interface_ids, subnets=None, *, provider_default=None):
    defaults = 0
    for route in routes:
        attrs = _unique_attrs(route['attributes'])
        family = route['family']
        table = _u32(attrs[15]) if 15 in attrs else route['table']
        prefix = route['destinationPrefixLength']
        if provider_default is not None and prefix == 0:
            index, gateway = provider_default
            if (family != IPV4 or table != 254 or route['type'] != 1 or route['sourcePrefixLength'] or route['tos']
                    or attrs.keys() - {4, 5, 6, 12, 15, 20}
                    or attrs.get(4) != struct.pack('=I', index) or index not in interface_ids
                    or attrs.get(5) != ipaddress.IPv4Address(gateway).packed):
                raise ValueError('unexpected provider default route')
            defaults += 1
            continue
        if attrs.keys() - {1, 4, 6, 7, 12, 15, 20}:
            raise ValueError('route has unsupported attributes or indirect forwarding')
        kinds = {IPV4: 32, IPV6: 128}
        if table not in {254, 255} or family not in kinds or route['sourcePrefixLength'] or route['tos']:
            raise ValueError('unsupported routing table, family or selector')
        if route['type'] not in {1, 2, 3, 5} or not 0 < prefix <= kinds[family]:
            raise ValueError('route kind or default route is outside the reviewed networks')
        if 4 not in attrs or _u32(attrs[4]) not in interface_ids or 1 not in attrs:
            raise ValueError('route does not name a verified interface and destination')
        destination = ipaddress.ip_network((ipaddress.ip_address(attrs[1]), prefix), strict=False)
        if destination.max_prefixlen != kinds[family]:
            raise ValueError('route destination family mismatch')
        if subnets is not None:
            allowed = subnets[_u32(attrs[4])]
            multicast = table == 255 and route['type'] == 5 and destination == ipaddress.ip_network('ff00::/8')
            if not multicast and not any(destination.version == subnet.version and destination.subnet_of(subnet) for subnet in allowed):
                raise ValueError('route destination is outside the verified interface subnets')
    if provider_default is not None and defaults != 1:
        raise ValueError('expected exactly one provider default route')


def validate_rules(rules):
    priorities = {255: 0, 254: 32766, 253: 32767}
    seen = set()
    for rule in rules:
        family, dest, src, tos, table, reserved1, reserved2, action, flags = ROUTE.unpack(bytes.fromhex(rule['header']))
        attrs = _unique_attrs(rule['attributes'])
        # FRA_TABLE and FRA_PRIORITY are normal default selectors. Linux also
        # emits FRA_SUPPRESS_PREFIXLEN=-1 and FRA_PROTOCOL=kernel/unspecified.
        if any((dest, src, tos, reserved1, reserved2, flags)) or action != 1 or attrs.keys() - {6, 14, 15, 21}:
            raise ValueError('unexpected routing policy selector or action')
        effective_table = _u32(attrs[15]) if 15 in attrs else table
        priority = _u32(attrs[6]) if 6 in attrs else 0
        if family in {IPV4, IPV6}:
            allowed = priorities.get(effective_table) == priority
        else:
            # Kernel multicast routing rules are distinct from IPv4/IPv6 unicast.
            allowed = effective_table == {128: 253, 129: 254}.get(family) and priority == 32767
        if (not allowed or (family, effective_table) in seen or
                (14 in attrs and attrs[14] != bytes.fromhex('ffffffff')) or
                (21 in attrs and attrs[21] not in {b'\x00', b'\x02'})):
            raise ValueError('unapproved routing policy')
        seen.add((family, effective_table))
    if not {(IPV4, 255), (IPV4, 254), (IPV6, 255), (IPV6, 254)} <= seen:
        raise ValueError('missing built-in routing rules')


def inspect(expected_interfaces, provider=None):
    routes = []
    for body in dump(26, 24, bytes(12)):
        family, destination, source, tos, table, protocol, scope, route_type, flags = ROUTE.unpack_from(body)
        routes.append({'family': family, 'destinationPrefixLength': destination,
                       'sourcePrefixLength': source, 'tos': tos, 'table': table,
                       'protocol': protocol, 'scope': scope, 'type': route_type,
                       'flags': flags, 'attributes': attributes(body[12:])})
    addresses = []
    for body in dump(22, 20, bytes(8)):
        family, prefix, _, scope, index = struct.unpack_from('=BBBBI', body)
        addresses.append({'family': family, 'prefix': prefix, 'scope': scope, 'index': index,
                          'attributes': attributes(body[8:])})
    rules = [{'header': body[:12].hex(), 'attributes': attributes(body[12:])}
             for body in dump(34, 32, bytes(12))]
    sysfs = Path('/sys/class/net')
    if {path.name for path in sysfs.iterdir()} != set(expected_interfaces):
        raise ValueError('unexpected network interfaces')
    interfaces = {name: {key: (sysfs / name / key).read_text().strip()
                         for key in ('ifindex', 'iflink', 'address', 'flags')}
                  for name in sorted(expected_interfaces)}
    subnets = {int(info['ifindex']): [] for info in interfaces.values()}
    for address in addresses:
        attrs = _unique_attrs(address['attributes'])
        for key in (1, 2):
            if key in attrs:
                ip = ipaddress.ip_address(attrs[key])
                subnet = ipaddress.ip_network((ip, address['prefix']), strict=False)
                if not subnet.prefixlen or (ip.version == 6 and ip.is_link_local and not
                                            subnet.subnet_of(ipaddress.ip_network('fe80::/10'))):
                    raise ValueError('interface address has an unsafe prefix')
                subnets[address['index']].append(subnet)
    default = None
    if provider is not None:
        mac, gateway = provider
        index, = (int(link['ifindex']) for link in interfaces.values() if link['address'].lower() == mac.lower())
        default = (index, gateway)
    validate_routes(routes, set(subnets), subnets, provider_default=default)
    validate_rules(rules)
    forwarding = {family: Path(path).read_text().strip() != '0' for family, path in {
        'ipv4': '/proc/sys/net/ipv4/ip_forward',
        'ipv6': '/proc/sys/net/ipv6/conf/all/forwarding',
    }.items()}
    return {'interfaces': interfaces, 'routesAllTables': routes, 'addresses': addresses,
            'policyRules': rules, 'forwarding': forwarding}


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('interfaces', nargs='+')
    parser.add_argument('--provider-default', nargs=2, metavar=('MAC', 'GATEWAY'))
    args = parser.parse_args()
    print(json.dumps(inspect(args.interfaces, args.provider_default), sort_keys=True))
