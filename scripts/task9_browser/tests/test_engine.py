import json
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
import unittest

from scripts.task9_browser.engine import PodmanSession, RUN_LABEL
from scripts.task9_browser.execution import ComposeSnapshot
from scripts.task9_browser.gates import GateError
from scripts.task9_browser.lifecycle import Deadline
from scripts.task9_browser.window import WORKER


class Commands:
    def __init__(self, item):
        self.item = item
        self.called = []

    def run(self, args, **kwargs):
        self.called.append(tuple(args))
        if args[:2] == ['podman','inspect']:
            return CompletedProcess(args, 0, json.dumps([self.item]).encode(), b'')
        return CompletedProcess(args, 0, b'', b'')


class EngineTests(unittest.TestCase):
    def test_create_is_pinned_bounded_and_starts_only_captured_id(self):
        with TemporaryDirectory() as tmp:
            image = 'sha256:'+'c'*64
            render = {'name':'thought-khoral','services':{WORKER:{'image':image,'read_only':True}}}
            cfg = ComposeSnapshot(render,Path(tmp)/'active.json')
            cfg.freeze(render)
            item = {'Id':'a'*64, 'Image':image, 'Name':f'thought-khoral_{WORKER}_1',
                    'Config':{'Timeout':75,'Labels':{RUN_LABEL:'run-id','com.docker.compose.project':'thought-khoral',
                                                    'com.docker.compose.service':WORKER}},
                    'HostConfig':{'RestartPolicy':{'Name':'no'}},
                    'State':{'Running':False,'StartedAt':'2000-01-01T00:00:00+00:00'}}
            cmd = Commands(item)
            engine = PodmanSession(cmd,cfg,cfg,'run-id',render['services'],Deadline(120,20,lambda:10))
            cid = engine.create(WORKER,timeout_seconds=75,recovery=False)
            self.assertIn('--no-start',cmd.called[0])
            self.assertIn('--pull',cmd.called[0])
            self.assertIn('--timeout=75',cmd.called[0][cmd.called[0].index('--podman-run-args')+1])
            engine.start_exact(WORKER,cid,latest_start=15,timeout_seconds=75)
            self.assertIn(('podman','start',cid),cmd.called)
            item['Config']['Timeout']=0
            with self.assertRaises(GateError):
                engine.start_exact(WORKER,cid,latest_start=15,timeout_seconds=75)
            item['Config']['Labels'][RUN_LABEL]='other-run'
            with self.assertRaises(GateError):
                engine.create(WORKER,timeout_seconds=75,recovery=False)

    def test_isolated_project_inventory_rejects_shared_container(self):
        project = 'thought-khoral-task9-fixture'
        render = {'name': project, 'services': {WORKER: {}}}
        with TemporaryDirectory() as tmp:
            cfg = ComposeSnapshot(render, Path(tmp)/'active.json')
            item = {'Id': 'a'*64, 'Name': f'{project}_{WORKER}_1',
                    'Config': {'Labels': {'com.docker.compose.project': project,
                                          'com.docker.compose.service': WORKER}}}
            commands = Commands(item)
            session = PodmanSession(commands, cfg, cfg, 'fixture-run', render['services'], None)
            self.assertEqual(session.inventory(), {WORKER: item})
            self.assertIn(f'{project}_{WORKER}_1', commands.called[-1])
            item['Config']['Labels']['com.docker.compose.project'] = 'thought-khoral'
            with self.assertRaises(GateError):
                session.inventory()
