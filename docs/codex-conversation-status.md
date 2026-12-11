# Codex room conversations: cross-project status

## Task 9 live model switch — 2026-12-11

The supervised two-model fixture passed all four live cases with two fixture
humans. The run used worker `4d2e3da`, platform runner `1095d47`, and root
supervisor `a031131`.

After the worker restart, `gpt-6.1-sol` resumed the baseline's native thread.
The next turn switched to `gpt-6-sol` on that thread and returned the
intervening public code. An explicit fresh conversation used a distinct
native thread, restored `gpt-6.1-sol`, and returned the authorized room
baseline. All four turns used medium effort and had distinct native turn IDs.

All four public replies were committed and acknowledged. Each had fresh
context telemetry matching the effective model and stored result. The targeted
canary stayed out of the frozen contexts and replies. Both browsers verified
the transcript and reconnected after all seven base services recovered. The
supervisor removed the temporary provider network.

An earlier two-model attempt stopped during network startup before allocating
any tasks. Its retry reached the alternate turn, where the older worker
rejected a native model-switch warning and published no reply. The warning
was reproduced with the packaged CLI against a synthetic loopback provider,
and the rebuilt worker passed that same offline scenario before this window.
Live provider-denial handling, live tool and egress checks, registry image
release, aggregate packaged-stack acceptance, and production acceptance
remain open.

## Task 9 packaged provider-denial check — 2026-12-11

The packaged worker at `4d2e3da` passed a provider-denial check against a
synthetic loopback server with external networking disabled. The worker
acknowledged a baseline on `gpt-6.1-sol`, restarted, and submitted one
`gpt-6-sol` request on the same native thread. The server returned HTTP 403.
The worker retained the failed turn, surfaced `runtime_unavailable`, and
returned no reply artifact. Captured requests showed zero fallback requests
and zero additional requests when the failed task was replayed. The
provider error body stayed out of the result and logs.

Both model requests succeeded with the current credential in the live
two-model fixture. Live denial verification needs independent evidence that
a fixture credential can use the baseline model and is denied the alternate
model. Generic worker failures leave the provider's reason unclassified.

## Task 9 live effort and telemetry checks — 2026-12-11

The supervised isolated fixture passed all four live cases with two fixture
humans. The run used worker `16e3c8e`, platform runner `8094928`, and root
supervisor `a15a2e8`.

The admitted model completed the baseline and post-restart continuation at
medium effort, then continued on the same native thread at high effort and
returned the intervening public code. An explicit fresh conversation used a
different native thread, restored medium effort, and returned the authorized
baseline. The worker recorded four distinct native turn IDs.

All four replies had fresh context telemetry matching the effective model and
the stored result. The broker committed all four public replies and received
worker acknowledgements. The targeted canary stayed out of every frozen
context and reply. Both browsers verified the transcript and reconnected after
base service recovery. The supervisor removed the temporary provider network.

This window exercised one model. The later two-model window verified the
live model switch and default restoration.

## Task 9 live conversation checks — 2026-12-10

The supervised isolated fixture passed all three configured live cases
with two fixture humans. The run used worker `16e3c8e`, platform runner
`09271c0`, and root supervisor `6ab199a`.

- The baseline returned both exact public fixture codes.
- After a verified worker restart, the continuation returned the intervening
  room code on the same native thread with a distinct turn ID.
- An explicit fresh conversation returned the authorized room baseline on a
  distinct native thread and restored the configured defaults.

The broker committed all three public replies and the worker acknowledged
them. The targeted canary stayed out of every frozen context and reply. Both
browsers verified the transcript and reconnected after base service recovery.
The supervisor removed the isolated provider network.

This window covered the three conversation cases above. The December 11
window added the same-model effort switch and telemetry checks.

## Task 9 live baseline and continuation — 2026-12-09

The supervised isolated fixture passed the first live Codex turn and the
worker restart. Worker `521d0aa` returned both exact public fixture codes,
and the broker committed and acknowledged the reply. The targeted canary
stayed out of the turn context and reply.

The continuation reused the baseline's native thread and bound a distinct
turn, then failed with `context_mismatch` before publishing a reply. A
provider-free restart and resume capture with the packaged Codex CLI showed
a `thread/tokenUsage/updated` notification for the completed baseline turn
before the continuation's `turn/start` response. Replaying that notification
against the unchanged worker reproduced `context_mismatch` after the new
turn was bound. The control continuation completed. The live run did not
retain the raw notification stream.

The supervisor verified base service recovery and browser reconnection and
removed the provider network. That run ended before the continuation and
fresh-conversation checks passed.

## Earlier Task 9 checkpoints

The provider-isolated v3 browser retry passed four checks with two fixture
humans and verified base recovery.
[Browser execution record](task9-acceptance-resumption-2026-11-30.md#verified-provider-isolated-browser-retry--2026-12-01)

The November 30 readiness check verified both fixture humans' browser access.
The prepared packet retained the reviewed images and used a verified kernel
route inspector and a fresh internal-only provider network.
[Earlier readiness review](task9-browser-retry-readiness-2026-11-30.md)

Earlier activation attempt — 2026-11-30: startup stopped at actual route
inspection because the operator used `ip`, absent from the frozen image. The
supervisor restored seven healthy base services with original images and
protected state unchanged. Proxy/worker/mediator and corrected UI were not
started; no provider call or turn occurred. A replacement read-only kernel
inspector passed checks in the exact image. The earlier stalled browser
prerequisite was resolved in the later retry.
[Earlier execution report](task9-browser-activation-2026-11-30.md)

Earlier routing correction — 2026-11-30: the approved conversation HTTP proxy
is implemented and the rebuilt UI image passes seven actual nginx scenarios.
Four interruption-cleanup cases, 54 offline guards and five Compose tests pass;
independent re-review has no actionable findings. The
[correction report](task9-browser-routing-correction-2026-11-30.md) records the
exact local source and image for the updated packet. The v3 retry provides the
later browser and recovery evidence.

Prerequisite execution — 2026-11-30: the
[acceptance procedure](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md)
now records completed prerequisites: 54 offline guards, three composed cleanup
scenarios, five Compose tests, exact images/recipient checks and two independent
Safari fixture-human contexts pass. Private inputs are preserved outside Git.
The [execution report](task9-prerequisites-2026-11-30.md) records gateway restart,
nginx upstream refresh and the inactive invocation replacement. This evidence
belongs to preparation for the later browser window.

**Status as of 2026-11-25: experimental POC.** The provider-free worker and
reviewed room-integration changes are pushed to the owning repositories'
`main` branches. Packaged-stack and separately authorized live verification are
still open. This guide describes the coordinated milestone across the parent
repository and all seven direct-child projects; it is derived from their
approved specifications and coordinated implementation plan, which remain the
source of truth. The [current workspace guide](workspace-status.md) separates
canonical mains, the published v1.1 artifact and integrated consumer/profile
branches, including exact frozen source paths after integration HEADs advance.

The subsequent worker compatibility and [loopback firewall correction](task9-loopback-health-2026-11-24.md)
are integrated and published to worker/platform mains `423d4e8`/`60ec83c`. Their
kernel/package checks do not close
Task 9. The separately approved [existing database upgrade](task9-database-upgrade-2026-11-25.md)
is complete with original data and permissions preserved. The approved
[corrected startup](task9-corrected-startup-2026-11-25.md) reached all eleven exact
images and passed authenticated catalog/default reads on internal-only networks.
The subsequent [timed readiness run](task9-readiness-renewal-2026-11-25.md) passed
without model calls. Codex/mediator are off after the check and seven base services
are healthy. The [integration review](task9-compatibility-integration-review-2026-11-25.md)
is complete and the [source bundle is published](task9-compatibility-integration-2026-11-25.md).
Browser checks, live provider calls, and aggregate Task 9 acceptance were
still open at that checkpoint.
Canonical worker/platform mains now contain the reviewed corrections; other
component runtime sources retain their prior inputs.

The four release/consumer/profile branches are integrated and pushed to their
component mains. Nine production images are built; actual operator input/state/
Compose preflight now passes using existing cached shell Codex authentication.
The earlier 2026-11-23 authorized startup exposed adapter, packaging and database-readiness
blockers. Seven services remain running; Codex is disabled and the mediator is
stopped. P1 failed, browser B1 is unavailable and no model turn was requested.
The [activation result](task9-activation-2026-11-23.md) identifies the proposed
compatibility correction subsequently approved for local implementation. The
[correction report](task9-runtime-compatibility-2026-11-23.md) tracks isolated
fixes and remaining gates;
the [integration procedure](../.ai/specs/how/task9-integration-2026-11-23.md)
records its scope. The frozen profile, contract tag and component source inputs
are unchanged. Earlier unmerged descriptions retain their historical meaning.

Native worker portability is verified: all four AMD64/ARM64 Rust 1.85.0/1.93.1
cells and both production-package/policy-capture jobs passed at `9bcdbde`.
The evidence-only `8d233e4` revision also passed all six jobs. This is worker
evidence; full Codex room-stack, rendered-browser and live-provider gates remain open.

## Goal and boundary

Let a human explicitly address Codex in a ThoughtKhoral room. Codex uses
authorized room-wide conversation history, including relevant discussion that
happened while it was not responding. Authorized humans share the Codex thread
and can explicitly start a fresh thread without deleting the room transcript.
The independent Codex worker runs through the agent gateway and never connects
to room storage directly.

Milestone one is history-aware room participation. Directory-based
specification guidance and memory retrieval or writes are a separate future
milestone; they are not enabled by the current integration.

## Project responsibilities and current state

| Project | Responsibility | Current state |
| --- | --- | --- |
| [ThoughtKhoral root](https://github.com/thoughtkhoral/thought-khoral) | Product scope, cross-project contracts, decisions, and coordinated execution | Approved Codex What/How and implementation plan govern the milestone; Task 9 and aggregate acceptance remain open. |
| [Contracts](https://github.com/thoughtkhoral/thought-khoral-contracts) | Versioned conversation schemas and compatibility fixtures | Published v1.0.0 is unchanged. V1.1.0 is published and downloaded bytes verified; release tooling and released broker/UI consumers are integrated into main. |
| [Codex agent](https://github.com/thoughtkhoral/thought-khoral-codex-agent) | Independent provider-facing worker and native Codex session adapter | Adapter, durable receipts, authenticated transport and native history are implemented. Native Linux runtime/package-policy checks passed on AMD64/ARM64 at both supported compiler versions. Room storage stays outside the worker; provider credentials remain private to its operator/runtime. |
| [Room gateway](https://github.com/thoughtkhoral/thought-khoral-room-gateway) | Room authority, conversation reservation, authorized history, and persistence | Room-scoped conversation storage and reservation, bounded authorized history, lifecycle projections, and mediated defaults discovery are implemented. |
| [Agent gateway](https://github.com/thoughtkhoral/thought-khoral-agent-gateway) | Admission and mediation between the broker and Codex worker | Pinned Codex catalog, receipt, and normalized conversation mediation are implemented; Codex remains opt-in. |
| [Workspace UI](https://github.com/thoughtkhoral/thought-khoral-workspace-ui) | Human selection, shared session controls, settings, and context status | Explicit Codex targeting, shared continue/reset controls, model/effort settings, and context-usage status are implemented. |
| [Platform](https://github.com/thoughtkhoral/thought-khoral-platform) | Local service packaging and restricted provider egress | Opt-in packaging/egress and corrected source-copy inputs are published. The default deterministic stack passed its separately scoped smoke; full Codex packaged-stack acceptance remains open. |
| [Memory engine](https://github.com/thoughtkhoral/thought-khoral-memory-engine) | Separate room-scoped memory proof | Incubating graph and private mediated-ingestion proof only. It is not integrated into Codex milestone one; durable storage and Cognee remain deferred. |

## Evidence and limits

Component suites and the synthetic composed checkpoint are recorded by exact
source and integration revisions in the [coordinated implementation plan](../.ai/specs/how/codex-room-conversations-implementation-plan.md).
Provider-free checks cover history disclosure, durable recovery boundaries,
conversation lifecycle, settings behavior, and synthetic worker turns. They do
not establish a live provider conversation, real browser/Keycloak behavior,
packaged deployment, or production readiness. The v1.0.0 contract artifact is
unchanged. The [v1.1.0 contract release](https://github.com/thoughtkhoral/thought-khoral-contracts/releases/tag/thought-khoral-agent-conversation-v1.1.0)
is published at source `f1c8621`; fresh TAR/lock/sidecar downloads and all 156
payload hashes match the reviewed inputs. Canonical broker/UI now use released-v1.1
imports; historical candidate and v1.0 vendors remain unchanged.
Component verification does not establish assembled-stack interoperability.

The [approved native-worker How](https://github.com/thoughtkhoral/thought-khoral-codex-agent/blob/main/.ai/specs/how/linux-worker-acceptance.md)
and [retained evidence](https://github.com/thoughtkhoral/thought-khoral-codex-agent/blob/main/docs/evidence/linux-worker-acceptance-44599536091.json)
record clean source/final-lock identities, 46 tests per native compiler cell,
both immutable package builds and exact CLI proofs (44 model/effort cases across
eight models, resume and six unsolicited-tool refusals per architecture).
Both cleanup reports show zero owned containers remaining. Synthetic loopback
capture performs no provider inference. The [resumption report](resumption-status-2026-11-19.md)
distinguishes this evidence from historical emulated builds, default-stack smoke
and the still-open full Codex room-stack/browser/live checks.

## Remaining milestone-one work

Local preparation on 2026-11-20 completed reviewed released-v1.1 broker/UI
consumers and an exact packaged acceptance profile. The
[preparation report](task9-packaged-profile-preparation-2026-11-20.md) records
160 broker tests, 193 UI tests, 46 profile/guard tests and actual provider-free
worker package/capture/preflight evidence. These branches were subsequently
integrated and pushed on 2026-11-23; historical fixture pins and frozen acceptance
inputs remain unchanged.
The v3 retry later verified the provider-isolated browser scope. The
December 10 and 11 windows verified isolated live conversation cases.
Aggregate packaged-stack acceptance remains open.

The [2026-11-20 approved acceptance procedure](../.ai/specs/how/task9-packaged-acceptance-2026-11-20.md)
turns the remaining gates into an ordered review/run checklist. It identifies
the current source baseline, the v1.1 release/consumer prerequisite and the
historical live runner's older pins. Local implementation is authorized;
no packaged/browser/live gate is closed by that approval.

The provider-free history, recovery, and synthetic integration checks are
recorded complete. Task 9 and milestone acceptance still require:

- Live provider-denial behavior without fallback.
- Aggregate packaged-stack acceptance and live tool and egress isolation
  checks, followed by the final cross-project evidence and release review.

The coordinated plan maintains the task-level criteria and evidence.

## Later specification- and memory-guided workspace

The Codex repository's [guided-workspace What](https://github.com/thoughtkhoral/thought-khoral-codex-agent/blob/main/.ai/specs/what/guided-workspace.md)
is a draft future direction, not an implementation task. It proposes reviewed,
immutable guidance bundles, visible revisions, and a fresh native thread when
guidance changes. Before implementation, the projects need an approved bundle
format and publication/review process, provenance and retention rules, an
instruction-loading design for the pinned Codex version, and a separately
governed interface with the memory engine. Automatic memory writes and
arbitrary host paths remain outside the approved milestone-one scope.

## Governing references

- [Root specification index](../.ai/specs/README.md)
- [Codex conversation requirements](../.ai/specs/what/codex-chat-agent.md)
- [Codex runtime design](../.ai/specs/how/codex-chat-agent.md)
- [Codex coordinated implementation plan and evidence](../.ai/specs/how/codex-room-conversations-implementation-plan.md)
- [Codex component status](https://github.com/thoughtkhoral/thought-khoral-codex-agent/blob/main/docs/project-status.md)
