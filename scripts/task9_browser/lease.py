"""Engine-side guard for browser window workloads."""
from .gates import require

LEASE_ENV = 'THOUGHT_KHORAL_TASK9_LEASE_EPOCH'
LEASE_PREFIX = ['/bin/sh', '-ec']
LEASE_NAME = 'task9-window-lease'

# Leave time for clock resolution, process creation and signal delivery. The
# relative engine timeout remains armed separately. Absolute paths also make
# a missing tool fail closed instead of picking up a substitute from PATH.
LEASE_SCRIPT = '''
cutoff=${THOUGHT_KHORAL_TASK9_LEASE_EPOCH:-}
case "$cutoff" in
    ''|0*|*[!0-9]*) exit 124 ;;
esac
[ "${#cutoff}" -eq 10 ] || exit 124
now=$(/bin/date -u +%s) || exit 124
remaining=$((cutoff - now - 3))
[ "$remaining" -gt 0 ] && [ "$remaining" -le 3600 ] && [ "$#" -gt 0 ] || exit 124
exec /usr/bin/timeout --signal=KILL "$remaining" "$@"
'''.strip()


def lease_entrypoint(original):
    require(isinstance(original, list) and original and
            all(isinstance(value, str) and value for value in original), 'explicit original entrypoint required')
    return [*LEASE_PREFIX, LEASE_SCRIPT, LEASE_NAME, *original]


def verify_entrypoint(value):
    require(isinstance(value, list) and len(value) > 4 and
            value[:4] == [*LEASE_PREFIX, LEASE_SCRIPT, LEASE_NAME], 'absolute start guard missing')


def verify_lease(config, entrypoint, epoch):
    verify_entrypoint(entrypoint)
    require(config['Entrypoint'] == entrypoint, 'engine entrypoint differs from reviewed lease')
    values = [field for field in config['Env'] if field.startswith(LEASE_ENV + '=')]
    require(values == [f'{LEASE_ENV}={epoch}'], 'engine did not retain the exact absolute expiry')
