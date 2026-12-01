# Offline browser supervisor verification — 2026-11-30

## Packet integration and deadline verification

The packet runner now connects the supervisor to authenticated PKCE catalog and
defaults reads for Alice and Bob, read-only checks of the protected database
and recovery state, and attempt-scoped browser receipts. A recovery receipt
must identify a fresh challenge and a connected fixture room after shutdown.
The runner accepts one reviewed packet hash and uses the shared owner-only
Task 9 operator lock. [Packet runner](../scripts/task9_browser/packet.py)

Each opt-in entrypoint checks the engine's UTC clock before launching its
reviewed command. It exits with status 124 for an expired lease and limits an
accepted command to the remaining time. The supervisor checks clock agreement
before rendering the packet and verifies the actual frozen entrypoint, command,
and lease in the stopped container before issuing its start. Podman's relative
timeout and the detached watchdog remain independent shutdown controls.

| Check | Result |
| --- | --- |
| Full offline suite | 41 tests passed, including PKCE through a loopback HTTP fixture, stale browser receipts, private packet identity, and invalid or expired entrypoint leases |
| On-time Podman starts | The fixture workload ran under each of the three frozen images and was killed by the entrypoint limit before expiry, with exit status 137 |
| Delayed Podman starts | After a simulated client timeout and an inspection of the stopped fixture, each frozen image started after expiry and exited 124 without running the workload |
| Cleanup | All six disposable containers were removed. All seven base services reported healthy |

The disposable start proof used the real Compose and Podman commands with a
synthetic workload and networking disabled. It models the delayed engine start
with a deliberate second command after a simulated client timeout. It does not
measure the behavior of a contested production Podman request or cover a VM
clock jump after the clock agreement check. Run it from the workspace root with
`python3 -B -m scripts.task9_browser.tests.lease_probe`.

The next step is to assemble and preflight the owner-only v3 packet for the
actual stack. Bind the four original entrypoints and arguments, active and
recovery Compose renders, runtime mounts and namespace identities, fresh
internal network, reviewed firewall fingerprints, and source and credential
fingerprints. The packet checker is read-only with respect to the base stack.
The actual admitted browser window still needs execution and recovery evidence.
[Current procedure](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md)

## Browser evidence handoff after the v3 window

The v3 supervisor stopped on an observation failure after recording 113
identical isolation samples. It restored the base services and waited for a
browser reconnect acknowledgment until expiry. A later Safari reload and room
entry verified the restored connection. The original receipt retained only the
exception type, so the precise observation check that failed remains unknown.

The execution receipt now carries a fixed `failure_gate` value for sampled
runtime, isolation, catalog, database, and browser-report failures. The terminal
result exposes the same value as `failureGate`. Recovery failures can carry
their own gate identifiers. Exception text and subprocess output stay out of
both results.

Use the owner-only execution directory and attempt ID from the reviewed packet.
Rehearse before activation from the root checkout with the same permission
profile that the operator will use during the window. The rehearsal publishes
synthetic files in a disposable subdirectory, validates them through the
supervisor's readers, and removes the subdirectory.

```sh
python3 -B -m scripts.task9_browser.handoff rehearse "$run_dir"
```

Once the readiness marker appears, complete the four rendered checks. Confirm
the room entry and reload for Alice and Bob, the public and human-targeted
messages, the targeted Codex refusal, and the initial defaults and disclosure.
Submit completion only after all four checks pass with zero Codex turns and
before the marker's `workEndsAt` cutoff.

```sh
python3 -B -m scripts.task9_browser.handoff complete "$run_dir" \
  --attempt "$attempt" --checks-passed
```

Once `browser-recovery-request.json` appears, reload and explicitly re-enter
the restored room. Acknowledge the fresh connection before the request's
`expiresAt` cutoff, 45 seconds before admission expiry, using the fixture human
that reconnected. The command reads the request without printing the challenge.

```sh
python3 -B -m scripts.task9_browser.handoff recovered "$run_dir" \
  --attempt "$attempt" --actor alice --connected
```

Both commands publish each acknowledgment at most once. A `published` result
confirms the file write. The supervisor's execution receipt records acceptance
and the result of shutdown and recovery.

All 52 supervisor tests passed. A rehearsal in the private Task 9 state root
verified both file handoffs with the saved command permission.

## Earlier offline checkpoint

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

At this earlier checkpoint, packet integration and isolated verification were
still pending. The [earlier verification receipt](evidence/task9-browser-supervisor-offline-2026-11-30.json)
retains the results from that checkpoint.
