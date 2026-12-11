"""Pinned Compose creation and exact-ID Podman operations for the window driver."""
from datetime import datetime
import json
import re
import shlex

from .gates import require
from .lease import verify_lease
from .runtime import BASE_PROJECT, FIXTURE_PROJECT, image_id, verify_bindings
from .window import AGENT_NS, ATTEMPT_ORDER, OPT_IN, OWNER, PROTECTED

RUN_LABEL = 'org.thoughtkhoral.task9-browser-run'


def container_name(service, project=BASE_PROJECT):
    if service in {OWNER, AGENT_NS} and project == BASE_PROJECT:
        return service
    return f'{project}_{service}_1'


class PodmanSession:
    def __init__(self, commands, active, recovery, run_id, services, deadline, source_inputs=None):
        require(re.fullmatch(r'[A-Za-z0-9-]+', run_id), 'invalid run identity')
        self.project = active.reviewed.get('name', BASE_PROJECT) if active is not None else BASE_PROJECT
        require(self.project in {BASE_PROJECT, FIXTURE_PROJECT}, 'invalid Compose project')
        self.commands = commands
        self.active = active
        self.recovery = recovery
        self.run_id = run_id
        self.services = services
        self.deadline = deadline
        self.source_inputs = source_inputs
        self.shutdown = False

    def inspect(self, name, missing=False):
        cmd = self.commands.run(['podman', 'inspect', '--type=container', name], check=False, shutdown=self.shutdown)
        if missing and cmd.returncode and b'no such' in cmd.stderr.lower():
            return None
        require(cmd.returncode == 0, 'container inspection failed')
        items = json.loads(cmd.stdout)
        require(len(items) == 1, 'ambiguous container inspection')
        return items[0]

    def _attempt_owned(self, name, item):
        require(name in ATTEMPT_ORDER, 'protected or unreviewed container')
        labels = item['Config']['Labels']
        require(labels.get(RUN_LABEL) == self.run_id and labels.get('com.docker.compose.project') == self.project and
                labels.get('com.docker.compose.service') == name and item['Name'].lstrip('/') == container_name(name, self.project),
                'container not owned by this attempt')
        require(re.fullmatch(r'[a-f0-9]{64}', item['Id']), 'container identifier is not exact')

    def _inputs(self, recovery):
        snapshot = self.recovery if recovery else self.active
        snapshot.verify()
        if self.source_inputs is not None and not recovery:
            self.source_inputs.verify()
        return snapshot

    def create(self, name, *, timeout_seconds, recovery):
        require(name in ATTEMPT_ORDER and name not in PROTECTED, 'unreviewed create target')
        require((timeout_seconds is not None) == (name in OPT_IN), 'opt-in engine deadline is required')
        snapshot = self._inputs(recovery)
        create_args = ['--label', f'{RUN_LABEL}={self.run_id}']
        if timeout_seconds is not None:
            require(isinstance(timeout_seconds, int) and timeout_seconds > 0, 'invalid engine deadline')
            require(snapshot.reviewed['services'][name].get('restart', 'no') == 'no',
                    'reviewed opt-in restart policy must be disabled')
            create_args += [f'--timeout={timeout_seconds}', '--restart=no']
        args = ['podman-compose', '-f', str(snapshot.path), '--podman-run-args', shlex.join(create_args),
                'up', '--no-build', '--pull', 'never', '--no-recreate', '--no-start', '--no-deps', name]
        self.commands.run(args, timeout=30, shutdown=self.shutdown)
        item = self.inspect(container_name(name, self.project))
        self._attempt_owned(name, item)
        rendered_image = snapshot.reviewed['services'][name]['image']
        require(image_id(item['Image']) == image_id(rendered_image) and not item['State']['Running'],
                'created container has unexpected image or state')
        return item['Id']

    def start_exact(self, name, identifier, *, latest_start, timeout_seconds, bindings=None, recovery=False):
        self._inputs(recovery)
        item = self.inspect(identifier)
        self._attempt_owned(name, item)
        require(item['Id'] == identifier and not item['State']['Running'], 'start identity changed')
        if bindings is not None:
            verify_bindings(name, item, bindings)
        wait = 20
        if latest_start is not None:
            reserve = 3
            wait = min(wait, latest_start - self.deadline.clock() - reserve)
            require(wait > 0, 'latest safe engine startup has passed')
            require(item['Config']['Timeout'] == timeout_seconds and
                    item['HostConfig']['RestartPolicy']['Name'] in ('no', ''), 'engine timeout or restart policy mismatch')
        if name in self.active.leased_services:
            verify_lease(item['Config'], self.active.reviewed['services'][name]['entrypoint'],
                         int(self.deadline.expires_utc.timestamp()))
            require((item['Config']['Cmd'] or []) == self.active.reviewed['services'][name]['command'],
                    'engine command differs from reviewed lease')
        self.commands.run(['podman', 'start', identifier], timeout=wait, shutdown=self.shutdown)
        if latest_start is not None:
            require(self.deadline.clock() <= latest_start, 'engine start returned after latest safe startup')
            current = self.inspect(identifier)
            start = datetime.fromisoformat(current['State']['StartedAt'])
            require(start.timestamp() + timeout_seconds <= self.deadline.expires_utc.timestamp(),
                    'actual engine start and timeout exceed admission expiry')

    def inventory(self):
        result = {}
        for name in self.services:
            item = self.inspect(container_name(name, self.project), missing=True)
            if item is None:
                continue
            labels = item['Config']['Labels']
            require(labels.get('com.docker.compose.project') == self.project and
                    labels.get('com.docker.compose.service') == name and
                    item['Name'].lstrip('/') == container_name(name, self.project), 'unexpected container ownership')
            result[name] = item
        return result

    def recovery_inventory(self, captured):
        """Reconcile a creation that reported failure after allocation."""
        return {
            name: item for name, item in self.inventory().items()
            if name not in PROTECTED and self._can_recover(name, item, captured)
        }

    def _can_recover(self, name, item, captured):
        if captured.get(name) == item['Id']:
            return True
        if item['Config']['Labels'].get(RUN_LABEL) != self.run_id:
            return False
        self._attempt_owned(name, item)
        permitted = {cfg.reviewed['services'][name]['image'] for cfg in (self.active, self.recovery)
                     if name in cfg.reviewed['services']}
        require(image_id(item['Image']) in {image_id(image) for image in permitted}, 'unexpected recovery image')
        return True

    def stop_attempt_service(self, name, captured):
        require(name in OPT_IN, 'unexpected opt-in stop target')
        item = self.inspect(container_name(name, self.project), missing=True)
        if item and item['State']['Running']:
            require(self._can_recover(name, item, {name: captured}), 'cannot stop unowned container')
            self.stop(item['Id'])

    def stop(self, identifier):
        require(re.fullmatch(r'[a-f0-9]{64}', identifier), 'refusing non-exact stop target')
        self.commands.run(['podman', 'stop', '--time', '2', identifier], timeout=10, shutdown=self.shutdown)

    def remove(self, identifier):
        require(re.fullmatch(r'[a-f0-9]{64}', identifier), 'refusing non-exact removal target')
        self.commands.run(['podman', 'rm', identifier], timeout=10, shutdown=self.shutdown)
