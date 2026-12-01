from pathlib import Path
import tempfile
import unittest

from scripts.task9_browser.adapter import LocalAdapter
from scripts.task9_browser.execution import BoundedCommands, ComposeSnapshot
from scripts.task9_browser.gates import FrozenInputs, GateError
from scripts.task9_browser.lifecycle import Deadline
from scripts.task9_browser.lease import LEASE_ENV, lease_entrypoint
from scripts.task9_browser.window import FIXTURE_ROOM, MEDIATOR, OPT_IN, WORKER


class ProbeBinding:
    def __init__(self, active, recovery):
        self.active = active
        self.recovery = recovery
        self.observations = {}

    def verify_engine_clock(self, commands):
        pass

    def render_active(self, expiry, commands):
        return ComposeSnapshot(self.active,None,WORKER,leased_services=OPT_IN).bound_render(expiry)

    def render_recovery(self, commands):
        return self.recovery

    def browser_observations(self, run_id):
        return self.observations


class AdapterTests(unittest.TestCase):
    def test_rejects_reviewed_legacy_restart_policy_before_engine_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            active = {'services':{name:{'restart':'no', 'entrypoint':lease_entrypoint(['/bin/true']),
                                        'environment':{LEASE_ENV:'0'}} for name in OPT_IN},
                      'networks':{'thought-khoral-codex-provider':{'name':'fresh'}}}
            active['services'][WORKER]['environment']['THOUGHT_KHORAL_CODEX_ADMISSION_EXPIRES_AT']='reviewed'
            active['services'][MEDIATOR]['restart']='on-failure:3'
            restore = {'services':{}}
            snapshot = ComposeSnapshot(active,path/'active.json',WORKER,leased_services=OPT_IN)
            recovery = ComposeSnapshot(restore,path/'recovery.json')
            adapter = LocalAdapter(BoundedCommands(),snapshot,recovery,'fixture',path,FrozenInputs.capture([]),
                                   {},{'fresh':'fresh'},ProbeBinding(active,restore))
            with self.assertRaises(GateError):
                adapter.freeze_execution(Deadline(60,15))

    def test_browser_evidence_requires_all_cases_and_matching_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            binding = ProbeBinding({}, {})
            adapter = LocalAdapter(None,None,None,'fixture',Path(tmp),None,{}, {},binding)
            with self.assertRaises(GateError):
                adapter.observe(None,Deadline(60,15))
            binding.observations = {'attempt':'fixture','room':FIXTURE_ROOM,'fixtureHumans':['alice','bob'],'turnsSubmitted':0,
                                    'checks':{name:'passed' for name in ('pkce-callback-entry-reload',
                                        'ordinary-and-targeted-noninvocation','codex-targeted-delivery-refusal',
                                        'initial-defaults-and-disclosure')},'unreviewed':'discarded'}
            self.assertNotIn('unreviewed',adapter.observe(None,Deadline(60,15)))
            binding.observations['turnsSubmitted']=1
            with self.assertRaises(GateError):
                adapter.observe(None,Deadline(60,15))
            for changes in (
                {'turnsSubmitted': False},
                {'fixtureHumans': {'alice': 'private nested detail', 'bob': 'fixture'}, 'turnsSubmitted': 0},
            ):
                with self.subTest(changes=changes):
                    binding.observations.update(changes)
                    with self.assertRaises(GateError):
                        adapter.observe(None, Deadline(60, 15))
