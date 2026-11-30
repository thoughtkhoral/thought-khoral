import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest


class WatchdogProcessTests(unittest.TestCase):
    def test_watchdog_survives_killed_controller_and_closes_ready_marker(self):
        code = '''
import sys,time
from pathlib import Path
from scripts.task9_browser.lifecycle import Watchdog
marker, finished = sys.argv[1:]
stop = 'from pathlib import Path; import sys; Path(sys.argv[1]).unlink(); Path(sys.argv[2]).touch()'
Path(marker).touch()
watchdog = Watchdog([sys.executable, '-c', stop, marker, finished])
watchdog.start(delay=20, timeout=3)
print('armed',flush=True)
time.sleep(30)
'''
        with tempfile.TemporaryDirectory() as tmp:
            ready, finished = Path(tmp)/'ready', Path(tmp)/'finished'
            with subprocess.Popen([sys.executable,'-c',code,str(ready),str(finished)], stdout=subprocess.PIPE) as parent:
                self.assertEqual(parent.stdout.readline(), b'armed\n')
                parent.kill()
                parent.wait(timeout=3)
                cutoff = time.monotonic()+5
                while not finished.exists() and time.monotonic()<cutoff:
                    time.sleep(.025)
                self.assertTrue(finished.exists())
                self.assertFalse(ready.exists())

    def test_watchdog_uses_same_engine_connection_environment(self):
        from scripts.task9_browser.lifecycle import Watchdog
        with tempfile.TemporaryDirectory() as tmp:
            observed = Path(tmp)/'environment'
            action = 'import os,sys; from pathlib import Path; Path(sys.argv[1]).write_text(os.environ["CONTAINER_CONNECTION"])'
            watchdog = Watchdog([sys.executable,'-c',action,str(observed)],
                                environment={**os.environ,'CONTAINER_CONNECTION':'fixture-podman'})
            watchdog.start(delay=.1,timeout=2)
            try:
                self.assertEqual(watchdog.process.wait(timeout=4),0)
                self.assertEqual(observed.read_text(),'fixture-podman')
            finally:
                watchdog.process.stdin.close()
                watchdog.process.stdout.close()

    def test_real_sigint_and_sigterm_run_recovery_and_return_nonzero(self):
        code = '''
import signal,sys,os
from scripts.task9_browser.lifecycle import Deadline, supervise, termination_signals
class Operator:
    def preflight(self): pass
    def arm_watchdog(self, deadline): pass
    def start(self, deadline): pass
    def sample(self, deadline): pass
    def set_ready(self, value): print('ready', value)
    def observe(self, deadline): os.kill(os.getpid(), int(sys.argv[1]))
    def shutdown(self, deadline, restore_original): print('shutdown',restore_original)
    def verify_base(self, deadline): print('verified')
    def disarm_watchdog(self): pass
with termination_signals():
    sys.exit(supervise(Operator(),lambda:Deadline(60,20)).exit_code)
'''
        for number in (signal.SIGINT, signal.SIGTERM):
            with self.subTest(signal=number):
                completed = subprocess.run([sys.executable,'-c',code,str(int(number))],capture_output=True,timeout=5)
                self.assertEqual(completed.returncode, 1)
                self.assertEqual(completed.stdout.splitlines(), [b'ready True',b'ready False',b'shutdown True',b'verified'])
