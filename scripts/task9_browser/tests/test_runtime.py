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
