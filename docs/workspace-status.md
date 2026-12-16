# Current ThoughtKhoral workspace

Operator and maintainer resumption guide: exact checkouts, evidence, and open
gates. For concept buy-in and idea contribution, use
[concept and engagement](concept-and-engagement.md) instead of this page.

**Controlled room v2.** The released contract and the gateway, worker, UI
and platform implementations are on their respective `main` branches. The
December 8 packaged merge smoke test passed with two users and confirmed the
conversation and composer remained accessible at four viewport widths with
the participant drawer open or closed.
[Implementation plan](../.ai/specs/how/controlled-multi-agent-mvp-implementation-plan.md) · [Rehearsal record](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/docs/room-v2-rehearsal-2026-12-08.md)

**Codex Task 9.** The December 11 supervised fixture passed two-model live
continuation and reset. The hardened broker and worker images passed
provider-free verification after that run. Live rehearsal on those images,
registry-image release and production acceptance remain open.
[Live execution record](codex-conversation-status.md#task-9-live-model-switch--2026-12-11)

**Pi.** The contracts, room gateway, agent gateway, workspace UI and platform
integrations are on their respective `main` branches. The independent
`thought-khoral-pi-agent` repository owns the SDK and image build. Its CI passed
at `ccd86b9`. The local Task 4 fixture passed two packaged browser turns against
a self-hosted model with Keycloak, shared replies and reload.
[Pi implementation plan](../.ai/specs/how/pi-room-integration-plan.md)

[Current workspace source and evidence map](../.ai/specs/how/workspace-state.md)

The following dated notes record earlier attempts.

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

Updated 2026-12-03 from the [workspace-state specification](../.ai/specs/how/workspace-state.md),
[acceptance resumption plan](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md)
and [coordinated acceptance record](../.ai/specs/how/codex-room-conversations-implementation-plan.md).
This is the starting point for resuming work in this checkout. It separates
published artifacts, canonical runtime sources and verified local branches.

Earlier routing correction — 2026-11-30: the approved conversation HTTP proxy
was verified on an isolated platform branch and landed on `main` at `416e9e1`.
The rebuilt UI image passed seven actual nginx scenarios. Four interruption
cleanup cases, 54 offline guards and five Compose tests also passed. The
[correction report](task9-browser-routing-correction-2026-11-30.md) records exact
source and image identities for the updated packet. The later v3 receipt
records the successful provider-isolated browser retry.

The approved [compatibility source integration](task9-compatibility-integration-2026-11-25.md)
is published: worker main `423d4e8`, platform main `60ec83c` and the companion
workspace records. All three paths were fast-forwards, merged-tree checks pass
and immutable profile/image bytes are unchanged. Worker CI is passed (four native runtime jobs, both package/capture jobs and documentation) at the
recorded snapshot. Live provider and aggregate Task 9 acceptance remain open.

The accepted [provider-isolated readiness run](task9-readiness-renewal-2026-11-25.md)
retains its original executing source: 662.743 seconds, 22 samples and no model
calls. It ended with Codex/mediator off and seven base services healthy; source
publication did not reactivate them. Older local/unmerged checkpoint text in
this workspace and dated child documents is superseded by the source record.

## Implementation status

| Path | Implemented and verified | Next verification |
| --- | --- | --- |
| Governed room and reference agent | Canonical projects provide authenticated room events and replay, human `/decisions`, deterministic Action Items and pinned A2A reference tasks. | When the shared dispatcher is stopped, start `thought-khoral-agent-gateway` (do not force-recreate the whole stack when egress is healthy), then rehearse both deterministic paths with two humans. |
| Codex shared conversations | The December 11 supervised live fixture verified continuation after restart, a same-thread model switch and restored defaults on reset. | Rehearse on the hardened images and review aggregate Task 9 evidence. |
| Pi shared-room turns | Two Keycloak fixture users completed two live turns against a self-hosted model. Both browsers replayed each persisted Pi reply exactly once. | Rehearse Pi and Action Items together in one room with two humans. |
| Pi and Codex in the same room | The composer supports either agent. Platform `main` routes both APIs, and isolated nginx checks passed for both. | Build the combined profile and run alternating live turns with two fixture humans. |
| Room-scoped memory | The incubating POC proves private ingestion and in-memory provenance. | Durable memory, Cognee and a memory-derived proposer remain deferred. |

[Architecture and ownership](architecture.md) · [Codex execution record](task9-acceptance-resumption-2026-11-30.md#verified-provider-isolated-browser-retry--2026-12-01) · [Pi source, tests and image pins](../.ai/specs/how/pi-room-integration-plan.md)

The December 11 local base inventory showed seven healthy services. The
Reference Agent was healthy and the shared dispatcher was stopped. Codex and
Pi were inactive. The [demo walkthrough and limits](demo-readiness.md) are
derived from the
[workspace demo readiness](../.ai/specs/how/workspace-state.md#demo-readiness)
specification.

<a id="what-is-complete"></a>

## Recorded release and source evidence

- Conversation **v1.1.0 is published** at `f1c8621`. Recorded 2026-11-20 TAR,
  release lock, sidecar and all 156 payload files match the reviewed hashes.
  The published source includes the approved fast-uri 3.1.9 correction.
- Released-defaults broker/UI consumers are **integrated and pushed to main**.
  Broker source `673294e` passed 160 tests with one intentional external-agent
  ignore; UI `29a9400` passed 193 tests with one composed skip plus typecheck/build.
- Platform profile `996e188` fixes the exact released contract, six source
  inputs and verified local ARM64 image. Its 46 new/retained guards pass. Actual
  package/startup probes, byte-identical native capture and credential-free
  image/source preflight passed, with owned containers removed. Its runner/profile
  is now integrated and pushed to platform main.

Retained 2026-11-23 integration verification passed contracts, 160 broker tests (one intentional
external-agent ignore), 193 UI tests (one intentional composed skip), UI
TypeScript/build and all 46 profile/guard tests. Ten actual package/startup probes
pass; native policy recapture matches the retained ARM64 proof byte-for-byte.
Independent review found no actionable integration blocker. These results do
not close assembled-stack, browser or live-provider acceptance.

See the [release report](task9-release-preparation-2026-11-20.md) and
[profile-preparation report](task9-packaged-profile-preparation-2026-11-20.md)
for immutable source, image, proof, profile and artifact identities. Counts are
retained results from those exact inputs. The [2026-11-23 integration procedure](../.ai/specs/how/task9-integration-2026-11-23.md)
records the earlier released-consumer integration; the
[2026-11-25 compatibility execution](../.ai/specs/how/task9-compatibility-integration-execution-2026-11-25.md)
records the current source publication.
The [integration/preflight report](task9-integration-preflight-2026-11-23.md)
records nine successful production image builds, actual image/source verification
and cleanup. Its latest checkpoint also records reuse of existing shell Codex
authentication and five passing real-input/state/Compose checks. The earlier
missing-configuration state was resolved. Later authorized startup partially
failed: seven services remain running, Codex is disabled and the mediator is
stopped. P1 failed and browser B1 is unavailable. The
[activation report](task9-activation-2026-11-23.md) records actual observations and
the proposed compatibility correction; it supersedes the earlier startup gate.

## Which checkout contains what

| Location | Runtime content |
| --- | --- |
| Workspace root and organization | Workspace guidance and the organization profile. Workspace `main` tip `e72104f`; organization `main` tip `29eaf11` (2026-12-16) |
| Contracts `main` | Tip `17ac3fe`. Released tooling integrated at `7e1555f` and v1.1 source frozen at `f1c8621` |
| Room gateway `main` | Tip `6a5aa85`. Released Codex consumer acceptance source `673294e` |
| Workspace UI `main` | Tip `9802754`. Released Codex consumer acceptance source `29a9400` |
| Agent gateway `main` | Tip `bc9c6cf`, alongside deterministic Reference Agent and Codex mediation |
| Codex agent `main` | Tip `ea57b9e`. Published runtime compatibility source `423d4e8` |
| Memory engine `main` | Tip `85812ee`. Owns the incubating in-memory ingestion and provenance proof |
| Platform `main` | Tip `9559288`. Published Codex compatibility baseline `60ec83c` |
| Pi agent `main` | Tip `fb521d8`. Owns the independently built SDK worker, lockfile and standalone tests |

All projects remain independently versioned. Use the component `main`
checkouts for current Pi work and the exact revisions and images in the Pi
plan for historical fixture reproduction. Reproduce Task 9 historical inputs
from the durable commit SHAs below and the dated preparation/integration
reports—not from local release worktrees (retired 2026-12-16).

## Historical Task 9 release pins (2026-12-16)

The November 2026 packaged-profile integration used these branch names. Each tip
is an ancestor of that repository's current `main`. Local release worktrees were
removed. Remaining acceptance procedures should use the pinned commits (and
`main` where those commits are reachable), not a live worktree checkout.

| Repository | Former branch name | Pinned commit |
| --- | --- | --- |
| Contracts | `codex/task9-contract-release-20261120` | `7e1555feab8ecb55bf57fa021dc1dc68a7b3f111` |
| Room gateway | `codex/task9-broker-release-20261120` | `ad4d02561669ab2237f25be277e467937403cd03` |
| Workspace UI | `codex/task9-ui-release-20261120` | `3dc3ec73adf7bdd329fbf60edd317b980c7ed410` |
| Platform | `codex/task9-packaged-profile-20261120` | `ebc654e9ab96b72a614a344cee258d428b334dfd` |

On 2026-12-16 the dedicated “Preserve retained Task 9 release branch” rulesets
were removed and the four remote branch refs were deleted. Prefer SHA pins in
new procedures; do not recreate those branches for evidence.
[Git workflow and repository maintenance](../.ai/specs/how/git-workflow.md#durable-evidence-versus-local-convenience-checkouts)
[Preparation report](task9-packaged-profile-preparation-2026-11-20.md) ·
[Integration procedure](../.ai/specs/how/task9-integration-2026-11-23.md)

## Preserve exact preflight sources

The profile requires exact clean component commits. Documentation HEADs can
advance without changing those inputs. Before this refresh, clean detached
copies were retained and mapped in:

`/private/tmp/thoughtkhoral-task9-doc-refresh-sources-20261120/source-paths.json`

| Variable | Preserved source location |
| --- | --- |
| `TASK9_CONTRACTS_REPO` | `/private/tmp/thoughtkhoral-task9-contract-source-20261120` |
| `TASK9_BROKER_REPO` | `/private/tmp/thoughtkhoral-task9-doc-refresh-sources-20261120/thought-khoral-room-gateway` |
| `TASK9_UI_REPO` | `/private/tmp/thoughtkhoral-task9-doc-refresh-sources-20261120/thought-khoral-workspace-ui` |
| `TASK9_WORKER_REPO` | `/private/tmp/thoughtkhoral-task9-doc-refresh-sources-20261120/thought-khoral-codex-agent` |
| `TASK9_MEDIATOR_REPO` | `/private/tmp/thoughtkhoral-task9-doc-refresh-sources-20261120/thought-khoral-agent-gateway` |
| `TASK9_MEMORY_REPO` | `/private/tmp/thoughtkhoral-task9-doc-refresh-sources-20261120/thought-khoral-memory-engine` |

These temporary locations are local convenience, not durable published
artifacts. Recreate clean checkouts at the profile's immutable commits if needed.
Path overrides never change trusted revisions. The platform packet names the
actual clean executing platform HEAD; it is deliberately not self-pinned inside
the profile. Canonical platform main now supports explicit packaged-v1.1 profile
selection; component source overrides must still select the frozen inputs above.
For the separate `packaged-v1.1-runtime-compat` profile, keep the five unchanged
source pins and select worker `423d4e8`, available in its preserved compatibility
worktree. Platform main now contains both explicitly named profiles. Do not
replace historical proof source IDs with the current documentation/main HEAD.

## Next work and limits

The [2026-11-30 prerequisite execution](task9-prerequisites-2026-11-30.md)
resolves the initial blocking observations. All 54 offline guards, three composed
cleanup scenarios and five Compose tests pass, together with current source,
schema, exact-image and actual recipient checks. Local Task 9 convenience trees
`.worktrees/task9-acceptance-inputs-20261130/` and
`.worktrees/task9-regression-inputs-20261130/` were retired on 2026-12-16.
Durable evidence remains the packaged-source commits, archive/lock anchors, and
dated reports—not multi-hundred-megabyte local clones. Rematerialize from the
[acceptance resumption How](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md)
when a frozen layout is needed again. See the
[Git workflow](../.ai/specs/how/git-workflow.md#durable-evidence-versus-local-convenience-checkouts)
rule that forbids keeping `.worktrees/` copies merely as proof of completed work.

Private inputs are recovered/reprepared in durable owner-only storage outside
Git. The bridge/provider values are retained; a distinct invocation replacement
is prepared but inactive. Safari 27.2 normal/private contexts authenticate two
fixture humans and show both connected. The cleanup window restarted the same
gateway; an nginx reload of unchanged configuration refreshed its new address.
All seven base container IDs remain and protected volumes/state are preserved.
The routing-corrected packet was an input to the provider-isolated browser
work. The later v3 retry completed the no-turn browser checks and verified
recovery. The live procedure retains separate execution and acceptance gates.
[Task 9 procedure](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md)

Compatibility, firewall and existing-database prerequisites now have component
and provider-isolated timed readiness evidence. The [latest report](task9-readiness-renewal-2026-11-25.md)
records verified images, mounts, namespaces, private DNS, two-human reads,
continuous health/isolation sampling and final shutdown. Earlier partial attempts
remain historical evidence and were not relabeled as successes.

Worker/platform corrections and their root companion are integrated and pushed.
Worker CI is passed (four native runtime jobs, both package/capture jobs and documentation) at the recorded snapshot; consult the
[publication record](task9-compatibility-integration-2026-11-25.md) for actual run
links and results. The live-turn matrix and aggregate review are the remaining
Codex acceptance work. The UI's last verified base
address remains [localhost:8082](http://localhost:8082).

Memory remains an incubating in-memory/provenance proof, separate from Codex;
Cognee, durable memory, guided directories and open remote admission remain
deferred. Full Task 9, registry-image and production acceptance remain open.

## Project documentation

The [workspace documentation requirements](../.ai/specs/what/open-source-documentation.md)
require each project to maintain its own current documentation contract and a
derived documentation index. These links address canonical checkouts; prepared
branches have the same local paths with their own checkout applicability.

| Project | Documentation specification | Maintained documentation |
| --- | --- | --- |
| Contracts | [Documentation contract](https://github.com/thoughtkhoral/thought-khoral-contracts/blob/main/.ai/specs/what/public-documentation.md) | [Project index](https://github.com/thoughtkhoral/thought-khoral-contracts/blob/main/docs/README.md) |
| Room gateway | [Documentation contract](https://github.com/thoughtkhoral/thought-khoral-room-gateway/blob/main/.ai/specs/what/public-documentation.md) | [Project index](https://github.com/thoughtkhoral/thought-khoral-room-gateway/blob/main/docs/README.md) |
| Workspace UI | [Documentation contract](https://github.com/thoughtkhoral/thought-khoral-workspace-ui/blob/main/.ai/specs/what/public-documentation.md) | [Project index](https://github.com/thoughtkhoral/thought-khoral-workspace-ui/blob/main/docs/README.md) |
| Platform | [Documentation contract](https://github.com/thoughtkhoral/thought-khoral-platform/blob/main/.ai/specs/what/public-documentation.md) | [Project index](https://github.com/thoughtkhoral/thought-khoral-platform/blob/main/docs/README.md) |
| Codex worker | [Documentation contract](https://github.com/thoughtkhoral/thought-khoral-codex-agent/blob/main/.ai/specs/what/public-documentation.md) | [Project index](https://github.com/thoughtkhoral/thought-khoral-codex-agent/blob/main/docs/README.md) |
| Pi worker | [Documentation contract](https://github.com/thoughtkhoral/thought-khoral-pi-agent/blob/main/.ai/specs/what/public-documentation.md) | [Project index](https://github.com/thoughtkhoral/thought-khoral-pi-agent/blob/main/docs/README.md) |
| Agent gateway | [Documentation contract](https://github.com/thoughtkhoral/thought-khoral-agent-gateway/blob/main/.ai/specs/what/public-documentation.md) | [Project index](https://github.com/thoughtkhoral/thought-khoral-agent-gateway/blob/main/docs/README.md) |
| Memory engine | [Documentation contract](https://github.com/thoughtkhoral/thought-khoral-memory-engine/blob/main/.ai/specs/what/public-documentation.md) | [Project index](https://github.com/thoughtkhoral/thought-khoral-memory-engine/blob/main/docs/README.md) |

Update the contracts first, then their page/source maps and README navigation.
The current worker contract covers its implemented runtime, and the agent
gateway contract covers both deterministic reference tasks and opt-in Codex
mediation. These documentation requirements do not expand runtime authority.

## Maintaining this view

Update the applicable specs and accepted evidence first, then derive this guide
and the component pages. The [documentation reconciliation](../.ai/specs/how/documentation-reconciliation-2026-11-20.md)
records coverage and validation. Current tooling checks authored Markdown,
source links, hierarchy and identity; it does not generate prose or rewrite
specifications. Historical evidence and original anchors are retained.
