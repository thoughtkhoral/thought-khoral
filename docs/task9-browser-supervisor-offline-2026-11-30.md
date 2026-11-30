# Offline browser supervisor verification — 2026-11-30

The revised supervisor and Podman adapter are available as an offline candidate
under [`scripts/task9_browser/`](../scripts/task9_browser/). The earlier attempt
remains incomplete. Its original namespace, readiness and recovery results
are retained in the [execution report](task9-browser-r2-execution-2026-11-30.md).

| Check | Observed result |
| --- | --- |
| Failure reproduction against the previous supervisor | Missing mediator health metadata, removal blocked by a stopped dependent and success after a failed final sample reproduced against extracted code without starting services |
| Supervisor lifecycle and validation | 31 offline tests passed, including expired or missing observations, dependency order, protected identities, route dump errors, changed Compose inputs, both signals and detached watchdog operation after controller loss |
| Ordered firewall policy | Full IPv4 and IPv6 rule output is compared to independently supplied fingerprints. Fixtures reject extra ACCEPT, jump and forwarding rules |
| Actual route inspection | Ran the stricter helper in the frozen image on a network-none container. Four kernel route records and seven policy rules passed. The retained two-interface r2 route and policy records also passed revalidation |
| Actual Compose/engine boundary | Compose created a stopped disposable network-none container with an engine limit of four seconds and restart disabled. The exact-ID start exited after 4.519 seconds as measured from dispatch. The probe container was removed |

The test suite requires only Python's standard library. Run it from the root
checkout with `PYTHONDONTWRITEBYTECODE=1 python3 -W error::ResourceWarning -m unittest discover -s scripts/task9_browser/tests`.

The lifecycle checks each configured healthcheck and uses the authenticated
catalog and defaults responses to assess the mediator. It removes dependents
before owners using captured IDs and revokes readiness before shutdown. Local
commands share a fixed deadline and the detached watchdog inherits the same
Podman connection environment. The engine timeout adds a limit after a container
starts. No inferred provider request count is written. The watchdog emits its
own receipt so automatic and manual recovery remain independently attributable.

For a future execution packet, the adapter needs a bound implementation of its
read-only source and state checks, authenticated catalog requests and browser
observations. The fresh render must explicitly disable the mediator's existing
restart policy, and the reviewed firewall fingerprints and protected volume
identity must be supplied independently. Require actual two-interface namespace
and binding evidence for the fresh network. The engine timer begins on actual
start, so also verify how the packet handles a delayed remote start after a
local timeout and a watchdog inventory sweep. The fixture tests and disposable
engine probe establish neither this guarantee nor admitted browser acceptance.

The next supported action is packet integration and isolated verification of
those bindings before proposing deployment. The candidate has no executable
activation entry point. No live window, migrations or provider requests were
part of this work. The [hardening plan](../.ai/specs/how/task9-browser-supervisor-hardening-2026-11-30.md)
and [verification receipt](evidence/task9-browser-supervisor-offline-2026-11-30.json)
record the evidence and remaining work.
