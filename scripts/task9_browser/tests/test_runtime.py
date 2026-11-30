import tempfile
import unittest
from pathlib import Path

from scripts.task9_browser.gates import GateError
from scripts.task9_browser.runtime import verify_inventory, validate_render


def item(image='sha256:' + 'b'*64, mounts=None):
    return {'Id':'container1', 'Image':image,
            'State':{'Running':True, 'StartedAt':'start', 'Health':{'Status':'healthy'}},
            'Config':{'Healthcheck':{'Test':['CMD','health']}},
            'HostConfig':{'ReadonlyRootfs':True, 'NetworkMode':'container:owner', 'PidMode':'container:owner', 'PortBindings':{}},
            'Mounts': mounts or []}


class RuntimeTests(unittest.TestCase):
    def test_rejects_runtime_identity_namespace_image_mount_and_protected_drift(self):
        image = 'sha256:' + 'b'*64
        expected = {'worker': {'image':image, 'healthcheck':True, 'networkMode':'container:owner',
                               'pidMode':'container:owner', 'ports':{}, 'mounts':[]}}
        data = {'worker':item()}
        baseline = verify_inventory(data, expected)
        verify_inventory(data, expected, baseline=baseline)
        for changed in [item(image='sha256:'+'a'*64), item(mounts=[{'Destination':'/extra'}])]:
            with self.assertRaises(GateError):
                verify_inventory({'worker':changed}, expected, baseline=baseline)
        data['worker']['HostConfig']['NetworkMode'] = 'host'
        with self.assertRaises(GateError):
            verify_inventory(data, expected)
        data['worker']['HostConfig']['NetworkMode'] = 'container:owner'
        data['worker']['Id'] = 'replacement'
        with self.assertRaises(GateError):
            verify_inventory(data, expected, baseline=baseline)

    def test_rejects_noninternal_network_and_public_ui_bind_in_render(self):
        image = 'sha256:'+'b'*64
        render = {'name':'thought-khoral', 'networks':{'provider':{'internal':True}}, 'volumes':{}, 'secrets':{},
                  'services':{'ui':{'image':image,'read_only':True,'networks':['provider'],'ports':['127.0.0.1:8082:8080']}}}
        validate_render(render, {'ui':image}, {'provider'}, {})
        render['networks']['provider']['internal'] = False
        with self.assertRaises(GateError):
            validate_render(render, {'ui':image}, {'provider'}, {})
        render['networks']['provider']['internal'] = True
        render['services']['ui']['ports'] = ['8082:8080']
        with self.assertRaises(GateError):
            validate_render(render, {'ui':image}, {'provider'}, {})

    def test_internal_bridge_gateway_metadata_is_distinct_from_a_default_route(self):
        from scripts.task9_browser.runtime import verify_namespace
        attachments = {'one': {'id':'id1','internal':True,'gateway':'10.200.1.1','bridgeGateway':'10.200.1.1',
                              'mac':'01','address':'10.200.1.2/24'},
                       'two': {'id':'id2','internal':True,'gateway':'10.200.2.1','bridgeGateway':'10.200.2.1',
                              'mac':'02','address':'10.200.2.2/24'}}
        snapshot = {'interfaces':{'lo':{'ifindex':'1'},'eth0':{'address':'01','ifindex':'2'},
                                  'eth1':{'address':'02','ifindex':'3'}},
                    'addresses':[{'index':2,'prefix':24,'attributes':[{'type':1,'value':'0ac80102'}]},
                                 {'index':3,'prefix':24,'attributes':[{'type':1,'value':'0ac80202'}]}],
                    'forwarding':{'ipv4':False,'ipv6':False},'routesAllTables':[]}
        expected = {'one':'id1','two':'id2'}
        verify_namespace(snapshot, attachments, ['10.200.1.1','10.200.2.1'], expected)
        attachments['one']['gateway'] = '10.200.1.5'
        with self.assertRaises(GateError):
            verify_namespace(snapshot, attachments, ['10.200.1.1','10.200.2.1'], expected)
        attachments['one']['gateway'] = '10.200.1.1'
        snapshot['routesAllTables'] = [{'type':1, 'destinationPrefixLength':0, 'attributes':[]}]
        with self.assertRaises(GateError):
            verify_namespace(snapshot, attachments, ['10.200.1.1','10.200.2.1'], expected)
