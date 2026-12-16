# Current workspace state

**Controlled room v2.** The published `n2n-room-v2.0.0` contract is on
contracts `main`. The room gateway, agent gateway, UI, and platform
implementations are on their respective `main` branches. The December 8
packaged merge smoke test used two Keycloak users and included the UI drawer
fix at `9c36a33`. The conversation and composer stayed accessible with the
drawer open or closed at 1280, 768, 390, and 320 px.
[Coordinated plan](controlled-multi-agent-mvp-implementation-plan.md) · [Rehearsal record](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/docs/room-v2-rehearsal-2026-12-08.md)

**Codex Task 9.** On December 11, the isolated fixture verified a live
post-restart continuation, a model switch on the same native thread, and a
fresh session that restored the original model. All four turns had fresh
context telemetry. Both fixture browsers reconnected after recovery.
[Live execution record](../../../docs/codex-conversation-status.md#task-9-live-model-switch--2026-12-11)

**Pi.** Task 4 passed on the local packaged profile. Two Keycloak fixture
users completed live turns against a self-hosted model using the standalone Pi worker. Both
browsers displayed the two persisted replies before and after reload. The
independent Pi repository owns the SDK worker and image build. The plan
records the exact local image pins, earlier failures and diagnostic evidence.
[Pi implementation plan](pi-room-integration-plan.md)

| Component | Pi integration on `main` | Earlier review source | Verified implementation |
| --- | --- | --- | --- |
| Contracts | `d721154` | `b5e56bc` | `a6c7d00` |
| Room gateway | `7800d60` | `99ae9ef` | `bbcd411` |
| Agent gateway | `6af85f0` | `8582a6f` | `b7e1377` |
| Workspace UI | `bab6797` | `0a0176c` | `ef7b1b1` |
| Platform | `f89250a` | `16a5f80` | `16a5f80` |
| Independent Pi SDK worker | `d370a23` | `ccd86b9` | `ccd86b9` |

The component `main` checkouts are the starting point for Pi integration and
mock verification. The local Task 4 source is recorded at worker `f8773fb`
and platform `fd0dea6`. The plan retains the exact verified revisions and
image pins. The Codex platform review branch at `0e536dd` contains `22bb139`,
which sets a four-minute gateway service-token lifespan for new local realms.
The published Codex compatibility baseline remains `60ec83c`.
[Pi agent CI](https://github.com/thoughtkhoral/thought-khoral-pi-agent/actions/runs/46575056347)

## Demo readiness

Derived public pages follow
[open-source documentation criteria 12–14](../what/open-source-documentation.md#acceptance-criteria).
The [demo runbook](../../../docs/demo-readiness.md) and
[usage examples](../../../docs/usage-examples.md) are authored from this
section; they do not invent runtime profiles or evidence.

### Observed base inventory — 2026-12-11

The local inventory showed the workspace UI, room gateway, Keycloak,
PostgreSQL, memory engine, agent egress owner, and Reference Agent healthy.
The shared agent gateway dispatcher and the opt-in Codex services were
stopped. The Pi profile was inactive. The rehearsed base UI image was built
from `29a9400` and the broker from `673294e`. On that UI image, an open
**Participants** panel intercepted Send in Chromium; close the panel before
sending. Sibling-main rebuilds are a different image line and do not inherit
that workaround by assumption.

### Cold start before any base demo

Use the platform
[Start and verify](https://github.com/thoughtkhoral/thought-khoral-platform/blob/main/README.md#start-and-verify)
path from a `thought-khoral-platform` checkout with sibling component
repositories. That path creates the external PostgreSQL volume when absent
(honoring `THOUGHT_KHORAL_POSTGRES_VOLUME` when set), then runs
`podman-compose up --build -d` and `bash scripts/smoke.sh`. Open
`http://localhost:8082`. Sign in as `alice` / `bob` with the documented
dev-only passwords. Use two cookie-isolated browser sessions (separate
browser profiles, or one normal and one private window). Mint a fresh room
UUID rather than reusing the sample room when the preserved volume may
already contain history. Select mention targets from the `@` roster; do not
free-type unknown tokens. Stop with `podman-compose down`, which preserves
the volume. Profile file: base `compose.yaml`.

### Live click-path: two-human governed room

On the base profile at port `8082`:

1. Alice posts a room-wide update. Bob sees it without reloading.
2. Alice selects herself from the `@` roster and chooses **Mentioned
   participants only**. Alice sees the note; Bob sees only the public update.
3. Bob selects **Everyone in room** and posts a formatted `@action-items`
   item. Both browsers see the same completed Action Items result. Reload
   Bob's browser and re-enter the room if prompted. The public update and
   result reappear; the targeted note stays absent.
4. Alice enters `/decisions`, creates a draft, and confirms it. Bob opens
   **Collective memory** and sees the confirmed decision.

December 11 Chromium sessions verified all four steps on the pinned base
images above. Collective memory shows only human-confirmed decisions. The
memory-engine proof remains a developer inspection path, not a presenter
demo.

### Additional scenarios

| Scenario | Profile | Classification | Presenter requirements |
| --- | --- | --- | --- |
| Room v2 briefs and delegation | Opt-in multi-agent Compose profile on ports `15432`, `18080`, `18081`, `18082` | Live click-path after fixture handover | Use the [room v2 rehearsal](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/README.md#room-v2-rehearsal) procedure and the December 8 [image identities](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/docs/room-v2-rehearsal-2026-12-08.md#source-and-image-identities). Stop any Task 9 or other Compose project that still binds `18080`–`18082` before `node scripts/multi-agent-compose.mjs up`. Layout demos that need the composer with the participant drawer open use UI `9c36a33` (or a later image that includes that fix), not the December 11 base `29a9400` pin alone. |
| Base Reference Agent skills | Base `compose.yaml` with `thought-khoral-agent-gateway` running | Live click-path after restoring the dispatcher | On the December 11 inventory the Reference Agent container was healthy and the shared dispatcher was stopped. Start `thought-khoral-agent-gateway` before `summarize-context` or `extract-action-items`. Do not run the egress fail-stop recreate (`podman-compose -f compose.yaml up -d --no-build --force-recreate`) when egress and the Reference Agent are already healthy; that command recreates the shared PID/network namespace and bounces Keycloak/UI sessions. After a cold start and `smoke.sh`, the dispatcher is already up. The in-process Action Items Agent does not need that dispatcher. Rehearse both deterministic paths together after restore. |
| Pi shared-room turns | `compose.pi.yaml` plus reviewed private packet | Narrate-from-evidence, or live only with private inputs | Pi is inactive on the base stack. Operator steps live in the platform [Pi guide](https://github.com/thoughtkhoral/thought-khoral-platform/blob/main/docs/pi-local.md). Live model pins and secrets are outside Git. The combined Pi and Action Items sequence still needs a joint rehearsal. |
| Codex shared conversations | Codex packaged profile plus reviewed live packet | Narrate-from-evidence for ordinary demos | Codex is inactive on the base stack. Presenters narrate the [December 11 live record](../../../docs/codex-conversation-status.md#task-9-live-model-switch--2026-12-11). Do not treat Task 4 acceptance as a click-path: its fixture humans are Maya and Leo, and hardened images still need a fresh reviewed packet and supervised window. |
| Pi and Codex together | Combined profile not yet verified | Open rehearsal | Platform `main` routes both same-origin agent APIs. Simultaneous availability and alternating live turns in one room still need a combined profile, a workspace image built from that configuration, and a joint rehearsal. |

The [room v2 profile](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/README.md#room-v2-rehearsal) can reproduce the verified Brief Agent and Reference Agent demo when its ports are free. The shared live Pi and Codex scenario still needs its own combined profile and verification.

[Demo runbook and limits](../../../docs/demo-readiness.md) · [Codex live matrix](task9-acceptance-resumption-2026-11-30.md#task-4-separately-reviewed-live-window-and-acceptance)

The following dated notes record earlier attempts.

The November 30 readiness check verified both fixture humans' browser access.
The prepared packet retained the reviewed images and used a verified kernel
route inspector and a fresh internal-only provider network.
[Earlier readiness review](../../../docs/task9-browser-retry-readiness-2026-11-30.md)

Earlier activation attempt — 2026-11-30: startup stopped at actual route
inspection because the operator used `ip`, absent from the frozen image. The
supervisor restored seven healthy base services with original images and
protected state unchanged. Proxy/worker/mediator and corrected UI were not
started; no provider call or turn occurred. A replacement read-only kernel
inspector passed checks in the exact image. The earlier stalled browser
prerequisite was resolved in the later retry.
[Earlier execution report](../../../docs/task9-browser-activation-2026-11-30.md)

## Verified local routing correction — 2026-11-30

The approved narrow platform correction landed in platform `main` at
`416e9e1`. The November 30 browser packet retains clean execution commit
`b0bf95de7c706ac188819334af79b970298d0a30` and production UI build source
`2106cbe72eebeed025b959e1e37a227c0038028a`. The rebuilt image is
`sha256:685f3e5ab2af74be76a0855cf94e61e4d139b3fec9f085675d39aef46ce3b634`.
Seven baked-image proxy scenarios, four interruption-cleanup cases, 54 offline
guards and five Compose tests pass. Independent re-review has no actionable
findings. The five-file updated Compose packet validates all eleven image
identities, exact sources and an internal-only provider network.

The [correction report](../../../docs/task9-browser-routing-correction-2026-11-30.md)
and [updated packet](task9-acceptance-resumption-2026-11-30.md#routing-corrected-browser-packet)
retain the original verification details. That checkpoint left the running
stack and protected state intact, with provider and tool calls disabled.
Changed-image activation requires its own review.

## Approved browser window stopped at preflight — 2026-11-30

The maintainer approved the exact provider-isolated no-turn browser packet.
Unauthenticated models/defaults GETs reproduce a platform routing defect:
UI origin returns HTTP 200 HTML, direct broker returns HTTP 401 JSON. The
deployed nginx configuration has no conversation HTTP proxy, and the UI client
uses the UI origin. No deadline, network, Codex/mediator activation or provider
call followed the failed preflight. Seven base services remain available.
The [routing proposal](task9-browser-api-routing-proposal-2026-11-30.md) and
[execution report](../../../docs/task9-browser-window-2026-11-30.md) govern the
next corrective review. Prior prerequisite results below retain their scope.

## Prerequisites complete — 2026-11-30

The maintainer authorized proceeding with prerequisites. The
[current execution sequence](task9-acceptance-resumption-2026-11-30.md) and
[execution report](../../../docs/task9-prerequisites-2026-11-30.md) record:

- Six exact historical inputs and six separate exact packaged inputs are restored
  were previously under `.worktrees/task9-regression-inputs-20261130/` and
  `.worktrees/task9-acceptance-inputs-20261130/`. Both local convenience trees
  were retired on 2026-12-16 per the
  [Git workflow durable-evidence rule](git-workflow.md#durable-evidence-versus-local-convenience-checkouts);
  reproduce from the exact commits in the acceptance resumption How when needed.
  All pins are unchanged.
- All 54 offline guards, three actual composed cleanup scenarios and five Compose
  tests pass. Actual packaged source and read-only schema preflight pass.
- The exact bridge credential was recovered; saved provider authentication was
  reused, and a distinct inactive invocation replacement was prepared after
  zero-work checks. Final private inputs live in durable owner-only state outside Git.
- All eleven images and actual worker/mediator/broker recipient checks pass;
  disposable probes used network-none and scratch state, which was removed.
- Safari 27.2 normal/private contexts authenticate Alice/Bob and show both connected
  in the same room. Chrome permissions and browser security settings are unchanged.

The supervised cleanup window restarted only the captured gateway, retaining all
seven base container IDs and protected volumes. Its new network address required
an nginx reload of unchanged configuration; browser connectivity then passed.
Codex/mediator remain off, and original database/worker/mediator state is preserved
with zero Codex work. The exact proposed provider-isolated browser packet and
private Compose render are ready for scope review. No activation/provider window,
registry-image release or aggregate Task 9 acceptance is granted by preparation.
The [receipt](../../../docs/evidence/task9-prerequisites-2026-11-30.json) retains
actual identities/results and supersedes the earlier missing-prerequisite state.
Earlier readiness and publication evidence below keep their original scope.

## Compatibility source integrated and published — 2026-11-25

The approved three-repository bundle is integrated and pushed through exact
fast-forwards. Initial workspace publication is `5e0aac7`, followed by approved
status/evidence reconciliation. Worker main is `423d4e8`; platform main is
`60ec83c`. Their prepared branches/worktrees remain available. Contract/profile/
image identities and all other component runtime sources are unchanged.

Merged-tree checks pass: worker50/platform54/Compose5 plus worker quality and
root governance checks. Worker CI is passed (four native runtime jobs, both package/capture jobs and documentation) at the recorded snapshot;
actual workflow/job states are linked by the
[execution record](task9-compatibility-integration-execution-2026-11-25.md).
Earlier local/unmerged descriptions below and in dated child checkpoints are
historical. Source publication does not accept browser/provider/live or Task 9,
and did not reactivate the stack. The 662.743-second readiness evidence keeps
its actual original executing source identity.

## Source integration review ready — 2026-11-25

Worker `423d4e8`, platform `60ec83c` and companion root records passed independent
integration review. Fresh checks passed: 50 worker tests, 54 platform guards,
five Compose tests, worker quality/provenance checks and root documentation/
identity regressions. Refreshed origins match the recorded mains and all paths
are fast-forwards. The [integration proposal](task9-compatibility-integration-proposal-2026-11-25.md)
binds exact source commits, root companion scope and CI effects; merge/push
remain proposed. The timed-readiness/runtime checkpoint below is unchanged.

## Provider-isolated timed readiness passed — 2026-11-25

The approved fresh window completed 662.743 seconds of monotonic observation
with 22 health/isolation samples, unchanged service IDs/start times and zero
conversation allocations. Both fixture humans' catalog/default reads returned
HTTP 200 before and after observation. Actual image, mount, DNS and internal-only
Codex namespace checks passed. The mediator/Codex are now off; seven base services
are healthy. Protected containers/database volume and persistent state are
preserved, with zero recovery work. No model/provider/tool calls occurred.
The [execution record](task9-readiness-renewal-execution-2026-11-25.md) closes only
the timed readiness gate. Source integration/publication review, browser/provider
acceptance and aggregate Task 9 remain open. Earlier open-timed descriptions below
retain their historical checkpoint scope.

## Corrected startup subchecks verified — 2026-11-25

The approved provider-isolated startup reached all eleven exact-image services.
Actual mounts, namespace ownership and internal-only interfaces/routes passed.
Both fixture humans received HTTP 200 for models/defaults, with six efforts and
medium default. Eleven-minute stability remains unverified: continuous observation
was not established within the bounded attempt; a later retry stopped in its
read-only SQLite preflight. The corrected snapshot reader now passes. Codex and
the mediator are off; seven base services are healthy and conversation/recovery
allocations are zero. No provider/model calls or Task 9 acceptance occurred.
The [execution record](task9-corrected-stack-execution-2026-11-25.md) retains
scope. The next gate is the [fresh observation window](task9-readiness-window-renewal-2026-11-25.md),
which is proposed and not authorized. Earlier dated checkpoints retain their
historical scope. Local worker/platform corrections remain unmerged/unpublished.

## Database prerequisite complete — 2026-11-25

The separately approved existing-database upgrade is complete. The exact
0006/0007 transaction passed a fresh private restore before application; all six
earlier tables and existing ownership/grants were preserved. The existing
read-only schema check passes, gateway health and base HTTP availability are
restored, and seven base services run. Codex and the previously stopped mediator
remain off. The [execution record](task9-database-upgrade-execution-2026-11-24.md)
retains evidence and approval scope. Worker/platform corrections remain local;
the next step is the [corrected-stack startup review](task9-corrected-stack-startup-2026-11-25.md).
No changed-input activation, publication or provider call has been authorized.
Dated checkpoints below retain their historical scope.

## Local loopback correction — 2026-11-24

The maintainer approved the [bounded firewall amendment](task9-loopback-health-policy-amendment-2026-11-23.md).
The isolated platform branch now contains the narrow socketless empty-ACK
correction. Original-policy kernel RED leaves three clients in LAST_ACK; GREEN
leaves zero. Header, retained egress/fail-stop and all 54 profile guards pass.
The new exact ARM64 proxy image is built and package checks pass. Timed
verification and exact identities are recorded in the
[execution record](task9-loopback-health-execution-2026-11-24.md).
The change remains local and unmerged. Original profiles, worker image and
contract are unchanged; no existing-data upgrade, publication, changed-input
activation or provider call is authorized by this correction.

## Current integration checkpoint — 2026-11-23

Latest activation result: the maintainer approved starting the reviewed stack
without model calls. Seven base services remain running; the mediator subsequently
stopped with exit 1, separately from the Codex namespace shutdown. Its cause is
not established. The Codex namespace
watchdog stopped its owner/proxy/worker and Codex remains disabled. Authenticated
catalog/defaults return 503 despite successful native CLI initialization/listing
in an isolated fixture: the worker rejects pinned startup-notification metadata.
P1 failed and rendered-browser coverage is unavailable. The [activation record](task9-integration-2026-11-23.md#authorized-activation-partial-failure--2026-11-23)
and sanitized evidence supersede the earlier ready/not-activated status below.
The [compatibility proposal](task9-runtime-compatibility-proposal-2026-11-23.md)
was subsequently approved for bounded local correction; isolated branches are
tracked by the [execution record](task9-runtime-compatibility-execution-2026-11-23.md).
The original frozen inputs remain unchanged. No room model turn was
requested, and the database volume is preserved.

The maintainer authorized the [planned source integration and Task C preflight](task9-integration-2026-11-23.md)
with “proceed”. The four reviewed branches are now integrated and pushed to
their component mains. Merge conflicts were limited to Markdown applicability
and status text; reviewed runtime, artifact and profile bytes are unchanged.

| Component | Integrated canonical main | Frozen acceptance implementation |
| --- | --- | --- |
| Contracts | `7e1555feab8ecb55bf57fa021dc1dc68a7b3f111` | Published release source `f1c8621810c8c121c1aafc8e5a342d6626c4b843` |
| Room gateway | `ad4d02561669ab2237f25be277e467937403cd03` | Released consumer `673294e66fed2b6e98d73e08cfe4a23a0e5e4d48` |
| UI | `3dc3ec73adf7bdd329fbf60edd317b980c7ed410` | Released consumer `29a940012adfeb796f59c5b89b00cab7a4d0df68` |
| Platform | `ebc654e9ab96b72a614a344cee258d428b334dfd` | Profile implementation `996e1887234b8958a315279aa3d5aa194a7fad52` |

Worker, mediator and memory runtime inputs remain unchanged. The six clean
component snapshots and profile remain authoritative for acceptance; canonical
documentation/integration HEADs are not substitutions. The executing platform
packet names its actual clean merge commit. The published v1.1 tag is unchanged.

Fresh verification on the reconciled trees passes contracts fixtures and
release/candidate suites, 160 broker tests with one intentional external-agent
ignore, 193 UI tests with one intentional composed skip, and 46 platform
profile/guard tests. UI TypeScript/build passes. Ten actual worker package/startup
probes pass and the actual native capture reproduces the retained ARM64 proof
byte-for-byte. Independent review found no actionable integration blocker.
Owned database/package/capture fixtures were removed; the external database
volume is preserved. These remain component/provider-free evidence.

Latest operator checkpoint: existing shell Codex API authentication and its
`gpt-6.1-sol`/`medium` setting now provision the isolated worker without a new key
or host login/config/session import. Five actual real-input/state/Compose
preflight checks pass. An engine-native state volume satisfies ownership where
macOS shared directories did not. [The execution checkpoint](task9-integration-2026-11-23.md#existing-shell-authentication-reused--2026-11-23)
and sanitized cached-auth evidence supersede the earlier missing-configuration
state. Inputs are ready for separate activation review; no stack/provider is
activated. Human login tokens and runtime readiness follow authorized startup.

Nine exact-source production images are built and the reviewed worker image is
available. Actual image/source/package preflight passed; the private packet,
operator environment and immutable Compose image override are prepared. The
[earlier execution record](task9-integration-2026-11-23.md#execution-checkpoint--2026-11-23)
and sanitized evidence retain complete image/source identities. Assembled-stack,
private-DNS, real-browser, live-provider/tool/egress and Task 9 acceptance remain
open. Activation and provider approvals have not been asserted. Memory/guidance,
registry-image publication and production deployment remain separately scoped.

## Historical reconciliation — 2026-11-20

The following retained source map and preparation results describe the earlier
checkpoint. Its local/unmerged descriptions are superseded by the integration
table above; its frozen artifact/source identities remain unchanged.

Status: reconciled on 2026-11-20 under the maintainer's request to update specs
first and derive documentation from them, including the current workspace.
This view records accepted work; it adds no product or runtime scope. The
[coordinated plan](codex-room-conversations-implementation-plan.md), component
Hows, immutable artifacts and attributed evidence govern their exact claims.

<a id="repository-and-checkout-boundaries"></a>

## Repository and checkout boundaries at the November 20 checkpoint

At that checkpoint, ThoughtKhoral had this governance repository, seven
independently versioned components and the organization `.github` checkout. Root owns
cross-project context; components retain runtime and
documentation ownership. Catalog lifecycle/maturity values are unchanged.

| Component | Canonical runtime baseline | Additional verified source |
| --- | --- | --- |
| Contracts | `205b453`; historical candidate tooling/lock | Published v1.1 source `f1c8621810c8c121c1aafc8e5a342d6626c4b843`; release/evidence branch published |
| Room gateway | `248f059`; candidate defaults import | Released consumer `673294e66fed2b6e98d73e08cfe4a23a0e5e4d48`, local unmerged branch |
| UI | `2cfb8c1`; candidate defaults import | Released consumer `29a940012adfeb796f59c5b89b00cab7a4d0df68`, local unmerged branch |
| Platform | `26462d7`; historical runner | Profile implementation `996e1887234b8958a315279aa3d5aa194a7fad52`, local unmerged branch |
| Worker | `3f0318b40af8d5c9c47cc43e975b3db4836df983` | Native CI source `9bcdbde`, retained by `8d233e4`; verified local final-lock ARM64 image |
| Agent gateway | `48a72bcd6a8c668004e10fe2ae3cd01cdaf9361c` | Compatible published-v1.0 mediation; no new runtime changes |
| Memory engine | `7b4651839d1fbb41b426f80ca34712669da667f1` | Incubating in-memory/provenance proof; no Codex memory integration |

These are runtime-input revisions, not promises that documentation-only HEADs
equal them. At that checkpoint the three implementation branches were
`codex/task9-broker-release-20261120`, `codex/task9-ui-release-20261120` and
`codex/task9-packaged-profile-20261120`, then still local/unmerged, and the
contracts branch `codex/task9-contract-release-20261120` with its release tag
was published while contracts `main` had not yet merged that source.
Documentation followups may advance checkouts without changing frozen
acceptance inputs.

Disposition — 2026-12-16: those four tip commits are ancestors of each
repository's `main`. Local release worktrees were retired. Reproduce historical
Task 9 inputs from durable commit SHAs recorded in the
[workspace status historical pins](../../../docs/workspace-status.md#historical-task-9-release-pins-2026-12-16)
and dated preparation/integration reports. The preserve-release-branch rulesets
were removed and the remote branch refs deleted the same day; they are not
required for acceptance.

## Published release and local preparation

Conversation v1.0.0 remains immutable. Additive v1.1.0 was published with explicit
authorization at `2026-11-20T14:44:18Z`, tag source `f1c8621`. TAR SHA-256 is
`b0370e43627ce6044852df75bfbc4b749d904aa9cedcfc558c61bb4e07dc95ff`;
release-lock SHA-256 is
`b7f3ad928c5c17be7e936da4959b7e7e8555bb4ed3602fa62f71a8721f042d8f`.
Fresh downloads and all 156 payload hashes verify. The published source includes
approved fast-uri 3.1.9; source/extracted tests and online audits passed. Canonical
contracts main still retains its earlier lock/tooling.

Released broker/UI consumption is implemented and reviewed locally, not pending
implementation. Publication/integration/deployment remain pending. Historical
v1.0/candidate vendors and dependency locks are unchanged. Retained component
results are 160 broker tests plus one intentional external-agent ignore, 193 UI
tests plus one composed skip, and TypeScript/build. Counts apply to the exact
local sources, not canonical mains or new documentation-only revisions.

The prepared profile SHA-256 is
`7106f7e41a6bc13feab8a0b51fccde9b47fefca2d63980d551ed929eac1c1a71`.
It fixes six component inputs and local Linux ARM64 image
`sha256:2dd78cdf5eddb9ca271611998ea44fe6d6cfde6cfca8ba7d1d6c8858240b540d`.
Ten package/startup probes, exact native capture (44 model/effort cases, eight
models, resume, six refusals), actual credential-free image/source preflight and
46 profile/historical-guard tests passed. The image is local, not registry
publication. All owned verification containers were removed without using the
external application database volume. No application stack or provider call
was activated. Packaged/private-DNS/browser/live/tool/egress and production gates
remain open; memory/guidance/remote admission remain separately scoped.

## Exact source preservation during documentation updates

Preserve source/profile/vendor/artifact bytes; do not integrate runtime changes
into mains through documentation work. Six clean component source inputs are
retained by `/private/tmp/thoughtkhoral-task9-doc-refresh-sources-20261120/source-paths.json`:
contracts uses its detached release checkout; broker/UI/worker/mediator/memory
use detached snapshots of the exact commits above. TASK9_*_REPO may point to
these paths after documentation HEADs advance. The executing platform commit
is measured separately, avoiding a self-referential profile pin.

The maintained workspace entrypoint is derived `docs/workspace-status.md`.
CI validates authored documentation. The November 20 refresh covered the
seven components then present, the organization profile, and four Task 9
worktrees. The current documentation checks cover eight components. Dated
evidence retains its historical anchors. Keep runtime scratch and tokens outside
the documentation.
