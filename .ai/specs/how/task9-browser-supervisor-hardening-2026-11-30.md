# Provider-free browser-supervisor hardening — 2026-11-30

**Status:** The maintainer authorized offline hardening with “proceed”. The
[offline execution record](../../../docs/task9-browser-supervisor-offline-2026-11-30.md)
records the candidate, tests and remaining live bindings. The previous window is
closed. The next activation review depends on a concrete packet that binds the
local evidence callbacks and verifies engine startup against the fixed deadline.

**Evidence:** The [execution report](../../../docs/task9-browser-r2-execution-2026-11-30.md)
and [independent findings](../../../docs/evidence/task9-browser-r2-execution-2026-11-30.json)
record the observed failures and verified manual recovery. The original
[resumption scope](task9-acceptance-resumption-2026-11-30.md) still governs later
browser acceptance.

**Goal:** Prove the entire operational supervisor lifecycle offline before
consuming another bounded real-stack window. Correct the operational harness;
add no product feature, health endpoint or relaxed isolation policy.

## Required changes

1. Separate process liveness, configured engine healthchecks and application
   readiness. The mediator has no container healthcheck: require it running at
   the exact source/image/namespace identity and prove its authenticated
   catalog/default projections. Do not manufacture an engine health status.
2. Capture exact ownership and all affected IDs/mounts. Stop every opt-in
   dependent, remove namespace dependents before owners, preserve every protected
   container/state mount and attempt all independent recovery steps. Retain
   automatic and manual recovery outcomes separately. Verify browser/WebSocket
   connectivity after restored health/HTTP checks.
3. Use explicit lifecycle states. Publish readiness only after all gates; revoke
   it before stopping and on every error/signal. Set browser completion only
   after final validation. Any startup/sample/observation/recovery failure must
   remain a failure with a nonzero exit and an accurately classified receipt.
4. Bind one immutable UTC expiry and monotonic deadline. Budget each subprocess,
   sampling round and recovery operation against remaining time. Verify a
   separate shutdown watchdog so a blocked controller/command cannot leave
   opt-ins running past expiry. Stop dependents individually if owner shutdown
   fails, and never extend expiry during retries or recovery.
5. Validate the complete effective IPv4/IPv6 firewall policy, including ordering,
   before dependent startup and throughout observation. Substring checks for a
   jump and final REJECT do not prove default denial. Reject earlier ACCEPTs,
   alternate jumps, forwarding and unapproved namespace/route changes.
6. Validate/fingerprint the exact executing Compose data: all eleven images,
   immutable source identities, credentials by fingerprints only, secret/state
   destinations, protected external volume, namespace bindings, internal networks,
   loopback ports and fixed expiry. Execute those validated inputs; reject any
   source/render/input change before mutation. Never publish expanded secrets.
7. Make netlink reads fail closed on interrupted/truncated/error dumps and
   completion errors. Validate every table, relevant rule and indirect nexthop,
   including RTA_NH_ID; reject unapproved encapsulation/multipath/gateway/default
   routes. Retain complete actual inspection evidence privately.
8. Separate authority, requested actions and measured activity in receipts.
   Never initialize a provider request count and present it as an audited zero.
   Require explicit evidence for each accepted matrix row and preserve partial
   or unavailable coverage.

## Provider-free verification gate

The next offline iteration adds an absolute deadline check at each opt-in
container entrypoint. The supervisor freezes the same UTC expiry into the
window packet and the four container configurations. The entrypoint reads the
engine's clock before invoking the original command, refuses expired or invalid
leases and bounds accepted execution by the remaining time. Keep the relative
Podman timeout and detached watchdog as independent shutdown controls. Verify
clock agreement and the reviewed entrypoint in the engine before start.
Exercise this with a delayed start of an owned disposable container after the
simulated controller timeout and inventory sweep.

Bind operator evidence to the run identity and observe the loopback broker
through authenticated catalog/default GETs for both fixture humans. Preserve
bounded, read-only state checks and require a fresh browser recovery observation
after opt-in shutdown. Browser evidence must distinguish the two users, the
tested room and the actual recovery result.

Use deterministic synthetic engine/clock/command fixtures, plus disposable
network-none exact-image checks where necessary. Mount no real credentials or
runtime state in offline tests and change no running base services. Cover:

- mediator without a configured healthcheck; configured health failure and
  authenticated application readiness failure;
- stopped namespace dependents blocking removal; correct dependency order;
  stop/removal failure while remaining cleanup steps still run;
- startup failure, failure during every sampling/observation/final-validation
  phase, and failure during recovery; no false success or stale ready marker;
- SIGINT/SIGTERM, blocked command, supervisor/controller loss, deadline and
  insufficient remaining recovery budget; no expiry renewal;
- earlier firewall ACCEPT or alternate jump, wrong network/namespace, changed
  executing image/mount/input, and interrupted/error/indirect route dumps;
- protected IDs/mounts unchanged, exact opt-ins stopped, private data absent from
  public evidence, correct nonzero failure exits and classified manual recovery.

Retain RED reproductions for the observed defects and GREEN results after
correction. Obtain independent review of the complete supervisor/helper/test
surface. Only after the gate passes should a new exact browser packet be
prepared for fresh activation review. The browser contexts must still be
unlocked/working at that boundary; no security setting change is required.
