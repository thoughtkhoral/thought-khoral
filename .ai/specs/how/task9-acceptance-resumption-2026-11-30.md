# Task 9 acceptance resumption plan — 2026-11-30

**Current checkpoint.** The December 11 two-model live window verified a
model switch on the same native thread, restored defaults, and fresh
telemetry on all four turns. An earlier window verified a same-model
effort switch. Live provider-denial behavior and aggregate Task 9
acceptance remain open.
[Live execution record](../../../docs/codex-conversation-status.md#task-9-live-model-switch--2026-12-11)

The packaged worker returned a safe failure on a synthetic provider HTTP 403,
with no fallback request or reply artifact. Live denial verification requires
an approved fixture credential with confirmed access to the baseline model
and a confirmed restriction on the alternate model. Treat generic worker
errors as unclassified unless independent provider evidence identifies the
denial. [Packaged denial evidence](../../../docs/codex-conversation-status.md#task-9-packaged-provider-denial-check--2026-12-11)

**Earlier browser checkpoint.** The provider-isolated v3 retry accepted all four
rendered checks from two fixture humans with zero Codex turns and verified
base recovery. [Verified browser retry](../../../docs/task9-acceptance-resumption-2026-11-30.md#verified-provider-isolated-browser-retry--2026-12-01)

**Earlier offline hardening checkpoint:** The v3 packet runner and deadline guard pass
41 offline tests. Six disposable Podman runs verified on-time and delayed
starts on all three frozen images. Assemble and preflight the exact v3 packet
for the real stack before activation review. Earlier matrix results retain
their scope. [Verification record](../../../docs/task9-browser-supervisor-offline-2026-11-30.md)

**Earlier r2 result:** The maintainer approved the fresh r2 packet. The attempt
reached admitted UI controls, but operator-supervisor readiness and recovery
defects prevented acceptance. Manual recovery restored the original healthy base.
The [execution/audit](../../../docs/task9-browser-r2-execution-2026-11-30.md)
and [provider-free hardening plan](task9-browser-supervisor-hardening-2026-11-30.md)
supersede earlier next-activation instructions. No further window is ready.

**Earlier browser readiness:** The operator unlocked Safari's private fixture window.
Bob login/callback and explicit room entry pass, with Alice/Bob both online.
The [fresh-attempt packet](#fresh-attempt-after-inspection-correction) is prepared
for activation review; no new admission clock or runtime startup occurred.

**Subsequent activation result:** The approved changed-image attempt stopped
at actual route inspection because the operator used a utility absent from the
frozen image. The supervisor restored the healthy original-image base after
49.720 seconds. No proxy/worker/mediator or corrected UI startup occurred. The
[execution report](../../../docs/task9-browser-activation-2026-11-30.md)
records the verified operational-inspector correction and locked private-browser
prerequisite. The window is closed; no admission renewal or restart occurred.

**Latest execution:** The subsequently approved narrow routing correction is
implemented, tested and rebuilt locally. The
[correction report](../../../docs/task9-browser-routing-correction-2026-11-30.md)
records seven baked-image proxy tests, four interruption cases, 54 offline guards
and five Compose tests passing. The running stack is unchanged. The
[routing-corrected packet](#routing-corrected-browser-packet) supersedes the
original proposed packet for next activation review; the original preflight
failure and original approval retain their historical scope.

> **For agentic workers:** Use superpowers:executing-plans. Execute inline;
> delegation requires a separately selected execution mode.

**Status:** The maintainer authorized the review recommendation with “proceed
as recommended”: restore exact regression inputs and prepare the current
acceptance procedure. The subsequent prerequisite execution is complete: 54
offline guards, three composed cleanup scenarios, five Compose tests, exact
image/recipient checks and two independent fixture-human browser contexts pass.
The [execution report](../../../docs/task9-prerequisites-2026-11-30.md) records
credential recovery, the inactive invocation replacement and nginx recovery.
This is not approval of a new
activation/provider window. No runtime implementation change is proposed.

The subsequent instruction “proceed with prequisites” authorizes prerequisite
execution: recover the exact existing catalog-bridge credential, reuse saved
provider authentication, and prepare a distinct replacement internal invocation
credential only after read-only checks establish zero broker/worker/recovery work.
The replacement remains inactive until a reviewed activation packet consumes it.
Restore the exact bridge host file before any base gateway restart. An exclusive
cleanup-test window may stop only the captured base gateway container, run the
existing provider-free fixtures with warmed offline dependencies and then restart
that same container under a finally/supervisor deadline. Preserve every volume
and the other six base containers. Browser prerequisites may use a separate
supported browser without changing Chrome permissions or security settings.
No Codex/mediator activation, provider connectivity or model call follows this scope.

Restoration includes the UI-to-gateway WebSocket path, not just container health.
The cleanup restart changed the gateway network address; nginx retained its old
upstream and returned HTTP 502. After verifying actual gateway/DNS addresses and
running `nginx -t`, reload nginx's unchanged configuration in the existing UI
container. Verify browser room entry again. No image/configuration change or UI
container restart is needed for this operational recovery.

**Goal:** Finish milestone-one evidence using reproducible frozen inputs and
the existing Task 9 acceptance criteria.

**Architecture:** Root coordinates evidence; platform owns the existing runners
and Compose operations. Reconstruct exact checkouts from local Git objects,
preserve immutable profiles/images and existing state, then execute browser and
provider scenarios in separately reviewed bounded windows.

**Tech stack:** Existing Node test runner, Python, rootless Podman Compose,
PostgreSQL, real browser/Keycloak and packaged Codex CLI 0.160.0.

**Spec:** [Codex requirements](../what/codex-chat-agent.md),
[Decision 009](../decisions/009-codex-chat-agent.md),
[coordinated plan](codex-room-conversations-implementation-plan.md),
[acceptance matrix P1–C1](task9-packaged-acceptance-2026-11-20.md#acceptance-matrix),
[published compatibility sources](task9-compatibility-integration-execution-2026-11-25.md)
and [accepted timed readiness](task9-readiness-renewal-execution-2026-11-25.md).
This amendment supersedes their next-action instructions only where explicitly
stated below. Historical results and source identities retain their original scope.

## Global constraints

- Keep milestone-one behavior, contracts, CLI, image and profile bytes fixed.
- Keep Codex/mediator off during preparation. No provider/model/tool calls.
- Preserve the database volume and engine-native worker/mediator state.
- Keep credentials, tokens, receipts and raw captures outside every Git worktree.
- Keep historical synthetic inputs separate from current packaged inputs.
- No new API key is required. Reuse saved shell API authentication without
  importing host configuration or personal native sessions.
- Browser checks requiring turns belong to provider-authorized execution.
- Memory, guided directories, remote admission and production remain deferred.
- Failed/unavailable coverage stays explicit; it cannot count as acceptance.

## Historical input baseline — 2026-11-30

Platform source is `60ec83c06b1e4bbffcd5bdd69aee6575608e5e3a`; worker source is
`423d4e84985eb535caa66c7522c4191c6dbccad6`. Both remote main refs and the two
recorded successful worker CI runs were checked again on 2026-11-30.
Use the separate `packaged-v1.1-runtime-compat` profile, SHA-256
`14c5a784a1f6d8c944f25570f1b0dda741831178348ad7052ecb7301529d2f0c`.
The original `packaged-v1.1` profile remains unchanged, SHA-256
`7106f7e41a6bc13feab8a0b51fccde9b47fefca2d63980d551ed929eac1c1a71`.

| Component | Exact packaged source |
| --- | --- |
| Contracts | `f1c8621810c8c121c1aafc8e5a342d6626c4b843` |
| Broker | `673294e66fed2b6e98d73e08cfe4a23a0e5e4d48` |
| Mediator | `48a72bcd6a8c668004e10fe2ae3cd01cdaf9361c` |
| Worker | `423d4e84985eb535caa66c7522c4191c6dbccad6` |
| UI | `29a940012adfeb796f59c5b89b00cab7a4d0df68` |
| Memory | `7b4651839d1fbb41b426f80ca34712669da667f1` |

The November 30 preparation used six clean detached clones under the ignored workspace directory
`.worktrees/task9-acceptance-inputs-20261130/`. Its `sources.sh` exported all six
`TASK9_*_REPO` paths; `source-paths.json` recorded the mapping. Actual packaged
source preflight passed with those paths and the clean platform source above.
Those were local convenience copies, not published release artifacts. Disposition
— 2026-12-16: that directory was removed to reclaim disk; rematerialize by
checking out the six exact packaged-source commits in the table above when a
frozen local layout is required again.

The [eleven-image override](../../../docs/evidence/task9-corrected-stack-images-2026-11-25.json)
records the earlier stack. The historical broker pin `673294e` lacks
`fixtureScope` enforcement. Task 4 requires a rebuilt broker image and refreshed,
reviewed package pins before the next preflight.

Seven base services are healthy. Codex and mediator remain stopped. The former
port-8080 prerequisite was resolved in a supervised 96.284-second test window;
all three cleanup scenarios pass and the same gateway/container inventory was
restored. Nginx's unchanged configuration was reloaded after its upstream address
changed. Exact bridge recovery, reuse of saved API authentication and a distinct
inactive invocation replacement now pass recipient checks from durable owner-only
storage outside Git. Safari 27.2 native control verifies Alice and Bob in separate
normal/private contexts in the same room. Chrome and in-app controller limits
remain, but are no longer browser prerequisites. P1–C1 remain open at aggregate
Codex acceptance scope; the browser observations here cover the base stack only.

## Task 1: Restore and verify historical regression inputs

**Files:** Existing platform fixture metadata/runners are read-only. Local
restored sources lived in `.worktrees/task9-regression-inputs-20261130/` during
the November 30 preparation. Disposition — 2026-12-16: that convenience tree was
removed; rematerialize from the historical commits and archive/lock anchors in
this How and the dated evidence JSON when a frozen layout is required again.

- [x] Verify all historical commits exist in canonical local object stores.
- [x] Verify the two old temporary trees contain no regular files or symlinks;
  preserve their empty directory remnants before replacing them.
- [x] Clone exact clean detached sources, rebuild the candidate artifact and
  compare archive/lock hashes to the source-controlled anchors.
- [x] Retain restored sources under the ignored workspace directory, with
  `/private/tmp/codex-conversation-defaults` and
  `/private/tmp/codex-conversation-final-fix` as compatibility symlinks.
- [x] Run the five offline suites below: 54 tests pass.
- [x] Attempt the three composed cleanup scenarios and classify the result:
  unavailable at their intended assertion because port 8080 is already bound.
  They fail source-independent listener preflight, not a cleanup assertion.
- [x] In a separately arranged exclusive test window, require ports 8080,
  9091 and 9092 to be free, an accessible engine/PostgreSQL image and the pinned
  offline Cargo dependencies. Run the cleanup suite serially. Do not stop the
  existing gateway implicitly or describe the current three failures as passes.
  The authorized follow-up warmed the offline build, captured/restored the exact
  gateway under a deadline watchdog and passed failure/SIGTERM/SIGINT scenarios.
  The earlier listener failures remain classified as historical prerequisites.

Run from the canonical platform checkout:

```sh
node --test scripts/tests/codex-conversation-smoke.test.mjs \
  scripts/tests/codex-defaults-pins.test.mjs \
  scripts/tests/codex-packaged-pins.test.mjs \
  scripts/tests/codex-schema-readiness.test.mjs \
  scripts/tests/codex-runtime-compat.test.mjs
python3 scripts/tests/codex-compose.py
# Exclusive free-port test window only:
node --test --test-concurrency=1 scripts/tests/codex-conversation-cleanup.test.mjs
```

To reconstruct inputs again, read the exact commit/path tuples in the retained
platform `defaults-candidate-pins.json` and `smoke-codex-conversation.mjs` `pins`
table. For each tuple, use `git clone --shared --no-checkout` from its canonical
local repository into a new destination, followed by `git checkout --detach`
at that full commit. Verify clean status and HEAD before installing compatibility
symlinks. Preserve any existing files; never overwrite an unclassified tree.
From the exact candidate contracts clone run:

```sh
python3 scripts/build-conversation-candidate.py \
  --commit 1ea828f28725ddaaefa21d083473f9abbd777975 \
  --output /private/tmp/codex-conversation-defaults/artifacts
```

The builder requires an absent output commit directory. A pre-existing candidate
must instead pass `--verify` with the original external lock digest
`7914d32eae2487879a68405b5095a6b9aa91355f87529c43f4055844821902a9`.
Require archive digest
`fab59a486f6498b843467202debcb0768403bd57ba7dda41be2a01e5f23fdda8`.
Never re-anchor fixture metadata to make reconstruction pass.

**Exit:** Complete. All 54 offline guards and all three actual composed cleanup
scenarios passed. The same seven base container IDs remain; other six containers
were not stopped. UI-to-gateway WebSocket connectivity was verified after nginx
reload, beyond container health alone.

## Task 2: Finish a reviewable operator packet without activation

**Files:** Keep platform runtime files read-only. Prepare private configuration
outside Git and use the existing `live-operator-packet.runtime-compat.example.json`
as the packet schema/example. Root owns the sanitized report and receipt.

- [x] Reconstruct six exact current packaged inputs; pass real source preflight.
- [x] Verify existing database schema read-only: migrations 0006/0007 are ready.
- [x] Run five Compose interpolation/generated-argument tests without activation.
- [x] Recover the three private recipient credentials and matching policies.
  Reuse saved API authentication for the provider file. Do not print values or
  import sessions. Invocation/catalog credentials must be consistent across
  recipients and retained admission/recovery state; if original values cannot
  be recovered, explicitly review reprovisioning before activation. Do not
  silently synthesize replacements or assume the vanished paths remain usable.
  Follow-up authority above permits preparing a distinct inactive invocation
  replacement after zero-work checks. The exact bridge was recovered from the
  existing gateway process and restored to its base restart path. Provider and
  bridge values remain unchanged. All final private inputs are preserved outside
  Git under owner-only durable storage and pass actual recipient/package checks.
- [x] Restore a working real-browser controller and verify two independent
  fixture-human contexts before opening any admission window. Do not change
  Chrome security settings or substitute HTTP/jsdom evidence for browser proof.
  Safari 27.2 normal/private contexts authenticated Alice/Bob and showed both in
  the room roster. Alice's reload and explicit reentry passed; no message or
  model turn was sent. Chrome permissions and browser security settings are unchanged.
- [x] Recheck exact eleven images, native architecture, private credential
  ownership/recipient separation, state ownership, protected container/volume
  identities and current zero dispatch/recovery state. Inspect worker SQLite
  only through the approved read-only quiescent snapshot procedure.
  All eleven images are locally present with exact IDs/native ARM64 architecture.
  Existing worker/mediator ownership is correct; worker copied SQLite,
  mediator recovery and PostgreSQL checks show zero work. Recipient probes used
  separate disposable scratch state, not the original writable runtime volume.
- [x] Render the exact Compose inputs privately, bind profile hash, actual
  executing platform/root commits, source paths, image IDs, fixture identities,
  cleanup ownership, supervisor/deadline and sanitized evidence destinations.
  Keep activation/provider/tool flags false until their concrete scope is approved.
  A proposed no-turn browser packet and internal-network Compose render are
  prepared. Their exact scope is below; final root commit/current-zero checks
  remain measured execution inputs, not reusable approval from this preparation.

**Exit:** Complete for prerequisite preparation. The proposed no-turn browser
packet is ready for scope review; activation/provider/tool approvals remain false.
Freshness, exclusive-operator and current-zero-work checks repeat immediately
before any later approved startup.

## Proposed next browser packet

The private packet SHA-256 is
`2a3e61eb355f685b4b317c934f1fe7990aae82c55375074818c4b290713d2b44`.
It uses the exact profile, component/platform commits and eleven-image override
above, and the prepared durable private input files. It is a browser-only
activation proposal, not a live-runner packet. No inference credential is sent
to a provider by rendering or preparing it.

- Fresh provider network:
  `thought-khoral-codex-browser-provider-20261130-r1`, `internal: true`.
  The existing Codex internal network must also remain internal; inspect real
  attachments/routes before starting proxy/worker/mediator. Reject name conflicts.
- Fixed admission expiry: startup UTC plus 3,600 seconds, set once only after
  approval; one supervisor owns startup, observation and shutdown before expiry.
- Two fixture humans in the dedicated room
  `09301130-2026-4000-8000-000000000001`, using Safari's independent contexts.
- Only current P1, B1 and no-turn B2/B4 portions listed in Task 3. No explicit
  Codex invocation, live runner, provider/tool probe, new model admission, build,
  pull, migration or source publication.
- Capture exact affected resource IDs and mounts first. Preserve the database,
  Keycloak, memory and original runtime state. Recreate owner/dependents only in
  the approved order; preserve unrelated networks. On failure stop opt-in services
  and restore the base, including nginx upstream re-resolution if the gateway
  address changes. Verify actual browser connectivity as well as health.
- At execution record actual clean platform/root revisions, current private
  input/profile/image fingerprints, exclusive-operator ownership and zero work.
  The packet records root base `ca50517` plus the local preparation draft; it does
  not claim those uncommitted documents are already a new published source.

## Routing-corrected browser packet

The maintainer approved this exact routing-corrected packet with “approved”
after the completed local correction and verification were presented. This
authorizes one 3,600-second provider-isolated no-turn browser window, including
controlled startup, the listed checks and shutdown/base recovery. Provider/tool
calls, source/image publication and aggregate acceptance remain excluded. The clean executing platform revision is
`b0bf95de7c706ac188819334af79b970298d0a30`. UI build source is
`2106cbe72eebeed025b959e1e37a227c0038028a`; their runtime/build inputs are
identical. UI source remains `29a940012adfeb796f59c5b89b00cab7a4d0df68`.
Use the new exact UI image
`sha256:685f3e5ab2af74be76a0855cf94e61e4d139b3fec9f085675d39aef46ce3b634`.

The updated owner-only packet is retained under the durable private root in
`routing-corrected-window-20261130/browser-window.proposed.private.json`.
Its SHA-256 is
`145cb937d08df66c613d17cbd771d917b6019c8bc1491d3425e16c08994d9768`.
Private values remain outside Git. The
[sanitized receipt](../../../docs/evidence/task9-browser-routing-correction-2026-11-30.json)
records the validated packet and image override identities.

Compose file order is the corrected platform's `compose.yaml`, its
`compose.codex.yaml`, the unchanged
[original eleven-image override](../../../docs/evidence/task9-corrected-stack-images-2026-11-25.json),
the new [UI-only override](../../../docs/evidence/task9-browser-ui-image-2026-11-30.json),
and the existing private internal-provider-network override. All eleven rendered
image identities and exact packaged sources passed preflight. Both profile
hashes and all six component pins remain unchanged. The provider network name
below was confirmed absent; it has not been created.

All other original bounded-window requirements below remain: fixed 3,600-second
admission from startup, exclusive supervisor, fresh internal-only provider network,
two fixture humans, no explicit Codex invocation/provider/tool calls, protected
state preservation and verified shutdown/base recovery. No deadline was started
or renewed during preparation. Record a clean reviewed root execution revision
before activation; local preparation documents are not a published source.
The prior frozen-image approval does not approve this changed image.

## Task 3: Provider-isolated browser window

The first approved preflight found the missing same-origin conversation proxy.
The routing correction and supervisor follow-up preceded the completed v3
retry. The execution receipt records the four no-turn checks and base recovery.
[Verified v3 result](../../../docs/task9-acceptance-resumption-2026-11-30.md#verified-provider-isolated-browser-retry--2026-12-01)

After Task 2 and review of the concrete window, reuse the accepted supervised
[startup/isolation/shutdown method](task9-readiness-window-renewal-2026-11-25.md)
with a fresh fixed admission deadline and fresh dedicated internal-only network.
Recheck actual interfaces/routes and bindings, not only rendered configuration.
Provider/tool flags remain false. Preserve PostgreSQL, Keycloak, memory and all
persistent state. Any unexpected allocation, loss of isolation or failed gate
stops opt-in services and restores the seven-service base.

- [x] Complete the v3 packet's preflight, runtime binding and final sample checks.
- [x] Record the two-human PKCE callback, explicit room entry and reload in the
  browser receipt.
- [x] Verify the no-turn checks for ordinary and targeted noninvocation,
  targeted Codex refusal, and initial defaults and disclosure.
- [x] Record zero submitted Codex turns and verify base recovery in the v3 receipt.

Shared continuation, busy/stale behavior and reply rendering with real turns
remain in Task 4. The report summarizes the reviewed observations. It links the
evidence record for the window while the operator receipts stay in private storage.

## Task 4: Separately reviewed live window and acceptance

The browser network deliberately blocks providers. A live run requires its own
reviewed provider-capable network/route configuration and fixed window; do not
reconnect the provider-isolated namespace in place. Recreate the exact owner and
dependent services using the existing default-deny proxy/kernel policy. Check
for pending recovery immediately before enabling provider connectivity.

Use the separate `scripts.task9_browser.live` supervisor with an owner-only
`task9-live-packet-v1` packet and scope `provider-live-fixture`. Review a fresh
set of exact workspace, platform runner, broker, and packaged component source
revisions together with their immutable local images. Use a broker build that
enforces the fixture scope at reservation and a runner that records the four
authenticated fixture message observations. Earlier images and profile pins
remain associated with their recorded windows. Bind the firewall digests,
dependency graph, volume names, private environment and recovery render.
Bind `runtimeBindings.initial` and
`baseContainerIds` to the current seven base containers. Set
`liveRunnerSource` to the clean runner checkout and fingerprint the separate
`liveOperatorPacket`. That runner packet names the current dedicated room, the
two reviewed `fixtureActorIds`, the broker's exact loopback origin, the approved
worker and database containers, and `live-runner.private.json` in the empty run
directory. The runner packet's `brokerImageDigest` and `workerImageDigest`
must match the packaged profile and the supervisor's active image inventory.
The fixture project uses `http://127.0.0.1:18080` and the base project
uses `http://127.0.0.1:8080`. Use the Compose names for the selected project. For
the fixture these are `thought-khoral-task9-fixture_thought-khoral-codex-agent_1`
and `thought-khoral-task9-fixture_thought-khoral-postgres_1`. For the base these are
`thought-khoral_thought-khoral-codex-agent_1` and
`thought-khoral_thought-khoral-postgres_1`. Recheck actual IDs immediately before
the run.

Set `fixtureScope` in the active broker policy to the reviewed `roomId`, Leo's
`requesterId`, and the ordered `turns`. Each turn contains `promptSha256`, `mode`,
`model`, and `reasoningEffort`. Hash the exact UTF-8 runner submission including
the `@codex-agent ` prefix. Use the reviewed default pair for the baseline,
post-restart continuation, and new session. Include the requested alternate
pair in the alternate turn only when the runner packet includes it and it
differs from the default. The recovery render omits `fixtureScope`.

The live provider bridge has a fresh exact name, subnet, and gateway. Runtime
inspection must show the captured namespace owner as its only attached
container. The worker and proxy join the captured owner's network and PID
namespaces. The IPv4 default route uses the provider bridge, and the Codex
internal bridge retains its isolation.

Run preflight from the pinned workspace checkout with the packet SHA-256.
Add `--activate` only for the approved window. The supervisor checks startup,
publishes `ready-for-browser.marker`, and reserves time for recovery within
the fixed deadline.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m scripts.task9_browser.live "$LIVE_PACKET" --sha256 "$LIVE_PACKET_SHA"
```

After readiness, refresh both fixture tokens and start the interactive runner.
If the runner requests a refresh, sign in as the same fixture human and
atomically replace that actor's owner-only token file before continuing.
When the runner asks for the worker restart, use the supervisor handoff.
Wait for `restart-worker.receipt.json` before continuing in the runner.
Signal `runner-finished` only after the runner exits successfully. After the
base stack returns and `browser-recovery-request.json` appears, reload and
re-enter the room in the authenticated fixture browser. Publish
`browser-recovered` for the actor who verified the connection. All handoffs
use the same reviewed packet and SHA-256 as the supervisor.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m scripts.task9_browser.live restart-worker "$LIVE_PACKET" --sha256 "$LIVE_PACKET_SHA"
PYTHONDONTWRITEBYTECODE=1 python3 -m scripts.task9_browser.live runner-finished "$LIVE_PACKET" --sha256 "$LIVE_PACKET_SHA"
PYTHONDONTWRITEBYTECODE=1 python3 -m scripts.task9_browser.live browser-recovered "$LIVE_PACKET" --sha256 "$LIVE_PACKET_SHA" --actor bob --connected
```

The broker admits only the reviewed ordered fixture submissions. At completion
the supervisor compares the runner's safe message and task fields to the
database and waits for the worker and mediator to persist the matching broker
acknowledgements within the fixed work budget. It then stops the opt-in
services, recreates the reviewed base configuration, and retires the owned
provider bridge. Completed receipts remain available for review.
The watchdog can stop owned opt-ins even if the supervisor process is lost.
Recover the base and verify it separately if the supervisor is killed before
it can perform recovery. The runner receipt still requires the manual
browser, native-session and policy evidence listed below.

- [ ] Review the fresh exact operator packet and activation/provider/tool scope.
  Both fixture users must see the exact model and effort set, catalog
  revision, and default pair in the reviewed broker policy. Exercise a
  second model only with provider account access and record missing coverage.
- [ ] Run real browser turn cases B2–B4 and L1–L3: two-human baseline/correction,
  targeted/cross-room exclusion, intervening delta, restart with same native
  thread, explicit New with distinct thread and room baseline, settings and usage.
- [ ] Use only this live runner selection, in the required interactive terminal
  with the private `TASK9_LIVE_OPERATOR_PACKET` and six `TASK9_*_REPO` paths:

```sh
node scripts/smoke-codex-conversation.mjs --live --allow-live \
  --acceptance-profile packaged-v1.1-runtime-compat
```

- [ ] Collect native thread/input/receipt and proxy/kernel evidence for I1–I2.
  The runner's API result alone cannot prove thread identity, context exclusion,
  tool denial or provider-key exclusion. Tool probes need explicit approval.
- [ ] Run applicable regressions R1, clean up owned resources C1 and verify the
  preserved database/state and healthy base. Record partial failures and all
  unavailable coverage; never turn unavailable second-model access into a pass.
- [ ] Review P1–C1 and the original Task 9 checklist together before accepting
  the milestone. Source publication, registry-image release and production
  deployment retain their existing separate scopes.

## Follow-on product decision

The Pi worker is a parallel development track with its own acceptance plan.
The packaged Pi profile passed local live validation with two Keycloak
fixture users, two shared replies from a self-hosted model and replay after reload.
[Pi implementation plan](pi-room-integration-plan.md)

After technical acceptance, observe two humans completing a real collaboration
workflow. Evaluate their ability to reconstruct an active decision and find
agent-result provenance, as proposed in the [product vision](../what/product-vision.md#evidence-needed-to-validate-the-vision).
Use those observations before selecting memory, guided workspaces or broader
agent interoperability. This plan establishes no adoption or productivity claim.

## Execution evidence

See the [resumption report](../../../docs/task9-acceptance-resumption-2026-11-30.md)
and [sanitized receipt](../../../docs/evidence/task9-acceptance-resumption-2026-11-30.json).

## Fresh attempt after inspection correction

The first changed-image window stopped at missing `ip` instrumentation and
restored the original base. The private-browser prerequisite is now resolved.
The [fresh-attempt report](../../../docs/task9-browser-retry-readiness-2026-11-30.md)
and [receipt](../../../docs/evidence/task9-browser-retry-readiness-2026-11-30.json)
record the complete proposed packet. SHA-256:
`05e6ab9f49d911fe04971e335228da41412948114e1962243ce00f5b6a1b7155`.

Use the same platform `b0bf95d`, UI image `sha256:685f3e5ab2af74be76a0855cf94e61e4d139b3fec9f085675d39aef46ce3b634`,
all component/profile pins and the same five-file order, with only the final
private provider-network override using fresh internal-only network
`thought-khoral-codex-browser-provider-20261130-r2`. The durable
`routing-corrected-window-20261130-r2` directory retains the proposed packet,
render, corrected inspector and single supervisor. All proposed-packet flags are false. The maintainer subsequently approved this
exact r2 packet with “approve”; its execution is now closed and incomplete, as
recorded above. That approval does not authorize another window.

After fresh activation approval, recheck current clean sources, both browser
contexts, exclusive ownership, zero work and protected state. Set the fixed
expiry once to startup plus 3,600 seconds; never reuse or renew the failed
window. Preserve its failure evidence. Require actual kernel route/interface
inspection, including all routing tables, before starting proxy/worker/mediator.
The read-only netlink inspector works in the exact frozen image and rejects all
six unsafe-route fixtures; its real two-interface namespace result remains open.
All original provider-isolated no-turn scope and shutdown/base-recovery
requirements apply. No model/provider/tool call or aggregate acceptance follows.
