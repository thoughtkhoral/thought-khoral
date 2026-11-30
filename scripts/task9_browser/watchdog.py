"""Detached watchdog process for local shutdown commands."""
import os
import select
import subprocess
import sys
import time


def main():
    cutoff, timeout = map(float, sys.argv[1:3])
    os.write(1, b'R')
    readable, _, _ = select.select([0], [], [], max(0, cutoff - time.monotonic()))
    if readable and os.read(0, 1) == b'D':
        return 0
    try:
        return subprocess.run(sys.argv[3:], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, timeout=timeout).returncode
    except (OSError, subprocess.TimeoutExpired):
        return 1


if __name__ == '__main__':
    sys.exit(main())
