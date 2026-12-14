# ThoughtKhoral repository map

ThoughtKhoral is organized as independently versioned repositories. The
catalog in [`project-catalog.yaml`](project-catalog.yaml) is the metadata source
for this map; repository status changes must be made through an issue and
reviewed with the relevant specification update.

## Product and governance

| Repository | Purpose | Status | Maturity |
| --- | --- | --- | --- |
| [`thought-khoral`](https://github.com/thoughtkhoral/thought-khoral) | Cross-project architecture, specifications, roadmap, and release coordination. | `active-development` | active |

## MVP components

| Repository | Purpose | Status | Maturity |
| --- | --- | --- | --- |
| [`thought-khoral-contracts`](https://github.com/thoughtkhoral/thought-khoral-contracts) | Versioned JSON Schema, room protocol documentation, and compatibility fixtures. | `mvp` | active |
| [`thought-khoral-room-gateway`](https://github.com/thoughtkhoral/thought-khoral-room-gateway) | Authenticated WebSocket room service, event persistence, replay, and authorization. | `mvp` | active |
| [`thought-khoral-workspace-ui`](https://github.com/thoughtkhoral/thought-khoral-workspace-ui) | React collaborative room UI, chat stream, memory drawer, and decision controls. | `mvp` | active |
| [`thought-khoral-platform`](https://github.com/thoughtkhoral/thought-khoral-platform) | Rootless local composition, development identity, and Kubernetes validation. | `mvp` | active |

## Incubating integrations

| Repository | Purpose | Status | Maturity |
| --- | --- | --- | --- |
| [`thought-khoral-memory-engine`](https://github.com/thoughtkhoral/thought-khoral-memory-engine) | Room-scoped POC collective memory, provenance, and temporal lineage. | `active-development` | incubating |
| [`thought-khoral-agent-gateway`](https://github.com/thoughtkhoral/thought-khoral-agent-gateway) | Mediated local A2A reference-agent foundation; remote admission and MCP deferred. | `active-development` | incubating |
| [`thought-khoral-codex-agent`](https://github.com/thoughtkhoral/thought-khoral-codex-agent) | Independent experimental Codex worker with native package evidence and a verified no-turn browser fixture. Live-turn and production acceptance remain open. | `active-development` | incubating |
| [`thought-khoral-pi-agent`](https://github.com/thoughtkhoral/thought-khoral-pi-agent) | Independent Pi SDK worker, standalone tests, and container build for the opt-in Pi room profile. | `active-development` | incubating |

## Dependency direction

The contracts repository is the compatibility authority. The room gateway and
agent gateway pin contract artifacts; the UI implements the retained v1 room
interface. See the [compatibility matrix](compatibility-matrix.md) for the
current revision and boundary. The platform builds checked-out or pinned room
gateway, memory engine, agent gateway, and UI sources, then composes those with
the reference agent for local integration. The memory engine remains
separately task-gated and Compose-only; neither incubating integration grants
remote-agent or production authority.

The controlled multi-agent components add a released room v2 consumer
path alongside v1. The room gateway owns admissions and task persistence,
the agent gateway owns Brief and Reference mediation, the workspace UI
projects the versioned transcript, and the platform packages the isolated
profile. [Rehearsal record](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/docs/room-v2-rehearsal-2026-12-08.md)

The independently versioned Codex agent establishes an agent implementation
boundary for future bring-your-own-agent support. Its foundation includes
specification-driven documentation and Apache 2.0 licensing. The provider-free worker and reviewed contracts, broker, mediator, UI, and
opt-in platform integration have been pushed to their owning repositories'
GitHub `main` branches for POC development. This is experimental code, not a
production-readiness claim. The v1.1 defaults artifact was published and its
downloaded assets verified on 2026-11-20. Release tooling, released broker/UI
consumers and the packaged profile were integrated and pushed on 2026-11-23;
production images are built and actual operator preflight passes using existing
cached shell Codex authentication. Authorized startup then exposed adapter,
packaging and database-readiness blockers; Codex is disabled and the mediator
is stopped. The [correction report](task9-runtime-compatibility-2026-11-23.md)
records dated local fix evidence. The corrections were published, and the v3
retry later verified the provider-isolated browser path. Live turns and
aggregate Task 9 acceptance remain open.
[Published compatibility sources](task9-compatibility-integration-2026-11-25.md) · [Browser execution record](task9-acceptance-resumption-2026-11-30.md#verified-provider-isolated-browser-retry--2026-12-01)
The 2026-11-19 maintenance changes are published. Native AMD64/ARM64 worker tests
passed on Rust 1.85.0/1.93.1; both Rust 1.93.1-built package-policy captures passed.
These results cover the native worker and its package policy.
See the [coordinated implementation plan](../.ai/specs/how/codex-room-conversations-implementation-plan.md)
for exact pushed integration commits and evidence.

The Pi SDK worker has its own repository and image build. Platform `main`
consumes the reviewed image through the opt-in Pi profile and owns the provider
proxy and composed verification. The workspace state records the integration
commits and the revisions used in each verification.
[Current workspace state](../.ai/specs/how/workspace-state.md)

## Where to contribute

Primary early contribution is **ideas and refinements via issues**, not
code-first pull requests. Read
[concept and engagement](concept-and-engagement.md), then open an issue in the
repository that owns the topic. The organization
[contribution guide](https://github.com/thoughtkhoral/.github/blob/main/CONTRIBUTING.md)
describes issue triage, specification approval, implementation, and supporting
documentation updates. You do not need to edit specifications directly.
