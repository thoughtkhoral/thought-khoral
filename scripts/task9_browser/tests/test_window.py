"""Complete lifecycle with a deterministic engine and the real gate/cleanup code."""
from copy import deepcopy
from pathlib import Path
import unittest

from scripts.task9_browser.gates import GateError, digest
from scripts.task9_browser.lifecycle import Deadline, Phase, supervise
from scripts.task9_browser.window import (
    AGENT_NS, BASE, BROKER, CODEX_AGENT, EFFORTS, FIXTURE_ROOM, MEDIATOR, OPT_IN, OWNER, PROTECTED,
    PROXY, REFERENCE, UI, WORKER, BrowserWindow, WindowInputs,
)

RULES = ('-P INPUT ACCEPT\n-P FORWARD ACCEPT\n-P OUTPUT ACCEPT\n-N THOUGHT_CODEX_EGRESS\n'
         '-A OUTPUT -j THOUGHT_CODEX_EGRESS\n-A THOUGHT_CODEX_EGRESS -j REJECT\n')


class EngineFixture:
    def __init__(self, fault=None):
        self.fault = fault
        self.events = []
        self.items = {name: self.make_item(name, 'old-', name not in OPT_IN) for name in [*BASE, *OPT_IN]}
        self.catalog_reads = 0
        self.ready = False
        self.watchdog = False
        self.runtime_expected = self.expected(self.items)
        self.inputs = WindowInputs(self.runtime_expected, {name:self.runtime_expected[name] for name in BASE},
                                   {name:set() for name in self.items} | {MEDIATOR:{REFERENCE, WORKER},
                                    PROXY:{OWNER}, WORKER:{OWNER, PROXY}, REFERENCE:{AGENT_NS},
                                    UI:{WORKER, BROKER}},
                                   dict.fromkeys(('ipv4','ipv6'), digest(RULES.encode())))

    @staticmethod
    def make_item(name, prefix, running, timeout=None):
        health = {} if name == MEDIATOR else {'Healthcheck':{'Test':['CMD','health']}}
        state = {} if name == MEDIATOR else {'Health':{'Status':'healthy'}}
        return {'Id':prefix+name, 'Image':'sha256:'+'a'*64,
                'Config':{'Timeout':timeout, **health}, 'State':{'Running':running, 'StartedAt':prefix, **state},
                'Mounts': [{'Destination':'/protected'}] if name in PROTECTED else [],
                'HostConfig':{'NetworkMode':'reviewed','PidMode':'reviewed','ReadonlyRootfs':True,'PortBindings':{}}}

    @staticmethod
    def expected(items):
        return {name:{'image':item['Image'],'healthcheck':name!=MEDIATOR,'networkMode':'reviewed',
                      'pidMode':'reviewed','ports':{},'mounts':item['Mounts']} for name,item in items.items()}

    def inventory(self):
        return deepcopy(self.items)

    def preflight(self, inputs):
        return self.inventory()

    def check_quiescence(self, *, shutdown):
        self.events.append('quiescence')

    def arm_watchdog(self, deadline, services):
        self.watchdog = True

    def disarm_watchdog(self):
        self.watchdog = False

    def freeze_execution(self, deadline):
        if self.fault == 'render':
            raise GateError('input drift')

    def stop(self, identifier):
        item = next(item for item in self.items.values() if item['Id']==identifier)
        item['State']['Running'] = False

    def remove(self, identifier):
        name = next(name for name,item in self.items.items() if item['Id']==identifier)
        if any(name in self.inputs.dependencies[dep] for dep in self.items):
            raise GateError('engine refused removal due to a dependent')
        del self.items[name]
        self.events.append(('remove', identifier))

    def create_internal_network(self):
        self.events.append('network')
        return {'first':'network-1','second':'network-2'}

    def create(self, name, *, timeout_seconds, recovery):
        self.items[name] = self.make_item(name,'new-',False,timeout_seconds)
        return self.items[name]['Id']

    def start_exact(self, name, identifier, **kwargs):
        self.items[name]['State']['Running'] = True
        self.events.append(('start',name))

    def wait_running(self, name, identifier, health):
        self.assertions = (self.watchdog, not self.ready)

    def inspect_isolation(self, identifier):
        entries = {'first':{'id':'network-1','internal':True,'gateway':'','mac':'01','address':'10.200.1.2/24'},
                   'second':{'id':'network-2','internal':True,'gateway':'','mac':'02','address':'10.200.2.2/24'}}
        sample = {'interfaces':{'lo':{'ifindex':'1'},'eth0':{'address':'01','ifindex':'2'},'eth1':{'address':'02','ifindex':'3'}},
                  'addresses':[{'index':2,'prefix':24,'attributes':[{'type':1,'value':'0ac80102'}]},
                               {'index':3,'prefix':24,'attributes':[{'type':1,'value':'0ac80202'}]}],
                  'forwarding':{'ipv4':False,'ipv6':False}}
        if self.fault == 'namespace':
            entries['first']['internal'] = False
        if self.fault in {'ipv6-dad', 'ipv6-dad-failed'}:
            if self.fault == 'ipv6-dad-failed':
                flags = '88000000'
            else:
                flags = '80000000' if 'inspect-isolation' in self.events else 'c0000000'
            sample['addresses'].append({
                'family': 10, 'index': 2, 'prefix': 64,
                'attributes': [{'type': 1, 'value': 'fe800000000000000000000000000002'},
                               {'type': 8, 'value': flags}],
            })
        self.events.append('inspect-isolation')
        return sample, entries, ['10.200.1.1'], dict.fromkeys(('ipv4','ipv6'), RULES)

    def retain_isolation_sample(self,*args):
        pass

    def isolation_identity(self,*args):
        return args

    def resolve_runtime(self, expected, started):
        return expected

    def read_catalog_and_defaults(self, actor):
        self.catalog_reads += 1
        code = 401 if self.fault == 'final-catalog' and self.catalog_reads > 2 else 200
        headers = (code, 'application/json', 'no-store')
        pair = {'model':'gpt-6.1-sol','reasoningEffort':'effort-medium','catalogRevision':'fixture'}
        identity = {'profileVersion':'thought-khoral.agent-conversation.v1'}
        models = {**identity, 'data':[{'id':pair['model'],'supportedReasoningEfforts':[{'id':effort} for effort in EFFORTS]}],
                  'catalogRevision':'fixture'}
        return (*headers, models), (*headers, {**identity, 'roomId':FIXTURE_ROOM, 'agentId':CODEX_AGENT, 'selectedSettings':pair})

    def check_database_zero(self):
        pass

    def set_ready(self, ready):
        self.ready = ready

    def observe(self, sample, deadline):
        if not self.ready or self.catalog_reads != 2:
            raise RuntimeError('observation preceded readiness')
        return {'browser':'fixture'}

    def begin_shutdown(self, deadline):
        if self.ready:
            raise RuntimeError('readiness did not revoke')

    def stop_attempt_service(self, name, identifier):
        if name in self.items:
            if identifier != self.items[name]['Id']:
                raise GateError('not owned')
            self.stop(identifier)

    def recovery_inventory(self, authorized):
        return {name:item for name,item in self.items.items() if item['Id']==authorized.get(name)}

    def restore_base(self, services):
        for name in set(services)-PROTECTED:
            self.items[name] = self.make_item(name,'restored-',True)
        return {name:self.items[name]['Id'] for name in services}

    def verify_opt_ins_stopped(self):
        if any(self.items[name]['State']['Running'] for name in OPT_IN if name in self.items):
            raise GateError('opt-in still running')
        return self.inventory()

    def verify_restored_browser(self):
        self.events.append('browser-recovered')


class FullWindowTests(unittest.TestCase):
    def test_ordered_real_gates_and_protected_state_survive_full_lifecycle(self):
        engine = EngineFixture()
        initial = {name:engine.items[name]['Id'] for name in PROTECTED}
        operator = BrowserWindow(engine,engine.inputs)
        report = supervise(operator, lambda:Deadline(3600,600))
        self.assertEqual(report.phase,Phase.COMPLETE)
        self.assertTrue(operator.recovery_verified)
        self.assertEqual(initial,{name:engine.items[name]['Id'] for name in PROTECTED})
        self.assertLess(engine.events.index('inspect-isolation'),engine.events.index(('start',PROXY)))
        self.assertIn('browser-recovered',engine.events)

    def test_waits_for_ipv6_duplicate_address_detection_before_starting_dependents(self):
        engine = EngineFixture('ipv6-dad')
        operator = BrowserWindow(engine, engine.inputs)
        report = supervise(operator, lambda: Deadline(3600, 600))
        self.assertEqual(report.phase, Phase.COMPLETE)
        self.assertGreaterEqual(engine.events[:engine.events.index(('start', PROXY))].count('inspect-isolation'), 3)

    def test_failed_ipv6_duplicate_address_detection_blocks_dependents(self):
        engine = EngineFixture('ipv6-dad-failed')
        operator = BrowserWindow(engine, engine.inputs)
        report = supervise(operator, lambda: Deadline(3600, 600))
        self.assertEqual(report.phase, Phase.FAILED)
        self.assertNotIn(('start', PROXY), engine.events)
        self.assertTrue(operator.recovery_verified)

    def test_failed_final_application_sample_restores_original_and_never_exits_zero(self):
        engine = EngineFixture('final-catalog')
        operator = BrowserWindow(engine,engine.inputs)
        report = supervise(operator, lambda:Deadline(3600,600))
        self.assertEqual(report.phase,Phase.FAILED)
        self.assertIn('final-sample',report.failure)
        self.assertEqual(report.failure_gate, 'catalog-alice-validation')
        self.assertIsNone(report.browser_observations)
        self.assertTrue(operator.recovery_verified)
        self.assertTrue(all(engine.items[name]['Id']=='restored-'+name for name in set(BASE)-PROTECTED))
        self.assertTrue(all(name not in engine.items for name in OPT_IN))

    def test_invalid_inspection_blocks_all_namespace_dependents(self):
        engine = EngineFixture('namespace')
        operator = BrowserWindow(engine,engine.inputs)
        report = supervise(operator, lambda:Deadline(3600,600))
        self.assertEqual(report.phase,Phase.FAILED)
        self.assertNotIn(('start',PROXY),engine.events)
        self.assertTrue(operator.recovery_verified)

    def test_input_drift_is_rejected_before_start_or_removal(self):
        engine = EngineFixture('render')
        operator = BrowserWindow(engine,engine.inputs)
        before = engine.inventory()
        report = supervise(operator, lambda:Deadline(3600,600))
        self.assertEqual(report.phase,Phase.FAILED)
        self.assertEqual(engine.inventory(),before)
