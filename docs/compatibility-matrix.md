# ThoughtKhoral compatibility matrix

This matrix records the released interface boundaries and local integration evidence. The
[contracts repository](https://github.com/thoughtkhoral/thought-khoral-contracts)
owns the normative room schemas and the separate Codex conversation profile.
Component releases and their contract locks remain the authority for a
particular build.

The published [room v2 release](https://github.com/thoughtkhoral/thought-khoral-contracts/releases/tag/n2n-room-v2.0.0)
adds `n2n.room.v2` and `agent-delegation.v1`. The room gateway and agent
gateway pin that artifact on the room v2 review branches. The workspace
negotiates v2 with v1 fallback. An unversioned client retained v1 replay,
mentions, decisions, and agent tasks during the December 8 packaged
rehearsal. [Rehearsal record](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/docs/room-v2-rehearsal-2026-12-08.md)

The Pi candidate uses `thought-khoral.room-text-turn.v1` and the separate
`/api/room-text-turns/v1` browser and `/internal/room-text-turns/v1` workload
namespaces. The contracts candidate defines the payloads. The broker owns
room admission, transcript scope, task authority and persisted replies. The
mediator calls the dedicated SDK worker, the UI consumes ordinary room reply
events, and the platform composes the reviewed image with provider isolation.
The independent Pi agent repository owns the SDK, image build and worker tests.
The local packaged Compose fixture passed two live turns against a self-hosted
model with two Keycloak users. Both browsers replayed the replies after reload.
[Pi implementation and image pins](../.ai/specs/how/pi-room-integration-plan.md)

The Pi and Codex browser builds have been verified separately. A combined
profile needs a workspace origin that can forward both namespaces before a
same-room dual-model demo. [Workspace demo checkpoint](../.ai/specs/how/workspace-state.md#demo-readiness)

Local released-v1.1 consumer branches were verified on 2026-11-20 and are
recorded in the [packaged-profile preparation report](task9-packaged-profile-preparation-2026-11-20.md).
They were integrated and pushed to canonical mains on 2026-11-23. The table
describes Codex source compatibility. Live Codex interoperability remains open.

| Component | Contract relationship | Local integration boundary |
| --- | --- | --- |
| Contracts | Publishes the retained `n2n.room.v1` JSON Schemas, protocol, and compatibility fixtures. | Contract artifacts only; no runtime library. |
| Room gateway | Retains the published room contract and conversation profile v1.0.0; resolved-settings validation now consumes released v1.1. Historical candidate vendor bytes remain unchanged. | Authenticated room WebSocket, task APIs, and separate /api/agent-conversations/v1 routes; room authority and persistence stay here. |
| Workspace UI | Retains the room v1 interface and published v1.0 vendor; resolved-settings validation now consumes released v1.1. The historical candidate remains explicitly unreleased. | Uses OIDC and WebSocket adapters; Codex controls require explicit host admission and do not own authorization. |
| Agent gateway | Retains its room-task contract pin and consumes published conversation profile v1.0.0. | Mediates the pinned reference agent and opt-in Codex worker; it has no direct room database access. |
| Codex agent | Pins the published conversation profile and uses a private authenticated worker transport. | Owns the provider-facing adapter/native state. Native Linux AMD64/ARM64 tests passed on Rust 1.85.0/1.93.1 and package captures on the pinned Rust 1.93.1 builder; no room database access. |
| Memory engine | Uses private authenticated ingestion rather than a browser room-protocol implementation. | Receives committed room events through the gateway; it remains separate from Codex milestone one. |
| Platform | Composes the pinned room, agent, and browser interfaces; Codex packaging is opt-in. | Local rootless Compose and Kubernetes-manifest validation; no production deployment claim. |

The contracts repository also owns the separate versioned Codex conversation
profile. Its v1.0.0 artifact is published and unchanged; additive v1.1.0 was
published and its downloaded assets verified on 2026-11-20. Broker/UI released
defaults consumption is now integrated; historical candidate pins are preserved.

The room gateway and agent gateway continue to pin retained room-contract
commit 1a44b6cfc19a4f5e668afb1ddb5241b2a0f1f72d. Updating that artifact is a
separate compatibility decision. The UI's retained-v1 constant does not replace
the contract artifact pin.

The conversation API uses the separate `/api/agent-conversations/v1` namespace.
The published v1.0.0 profile and archive are unchanged. The additive v1.1
defaults-discovery artifact, including `ResolvedSettingsView`, is published as
`thought-khoral-agent-conversation-v1.1.0` at verified source `f1c8621`.
The separately retained candidate on contracts `main` is unchanged. Broker/UI
use the exact released v1.1 vendor for defaults validation; retained candidate
pins still describe only their historical provider-free synthetic integration.
Component-source verification does not establish assembled interoperability. See the
[cross-project Codex status guide](codex-conversation-status.md) and the
[conversation plan](../.ai/specs/how/codex-room-conversations-implementation-plan.md)
for exact gates and evidence.

Remote third-party A2A/MCP admission, Cognee-backed memory, durable memory
storage, and production deployment have no compatibility claim in this matrix.
Live-provider and packaged-stack verification for the Codex POC remain open.

Worker-native evidence is retained under its approved [Linux acceptance How](https://github.com/thoughtkhoral/thought-khoral-codex-agent/blob/main/.ai/specs/how/linux-worker-acceptance.md)
and the [coordinated plan](../.ai/specs/how/codex-room-conversations-implementation-plan.md).
It does not publish a contract, image or interoperable full-stack release.
