# ThoughtKhoral architecture

> **Documentation draft.** This guide summarizes the current local system and
> opt-in agent designs. The architecture evolution brief tracks possible
> future boundaries. For the conference-room product ambition, see
> [concept and engagement](concept-and-engagement.md).
> [Root specifications](../.ai/specs/README.md) · [Component map](repository-map.md) · [Compatibility matrix](compatibility-matrix.md) · [Architecture evolution](../.ai/specs/how/architecture-evolution.md)

## Current local system

```mermaid
flowchart LR
    Browser[Human browser and workspace UI] -->|OIDC sign-in| Identity[Keycloak]
    Browser <-->|authenticated room WebSocket| Room[Room gateway]
    Room -->|persist room events and decisions| Store[(PostgreSQL)]
    Room -->|private ingestion of committed events| Memory[Memory-engine proof]
    Room <-->|authenticated task interface| Agents[Agent gateway]
    Agents <-->|pinned local A2A| Reference[Deterministic reference agent]
    Egress[Local egress owner] -.->|network controls| Agents
    Egress -.->|network controls| Reference
```

The **room gateway** is the authority for authorization, room event persistence, replay and delivery, and active-decision transitions. The **workspace UI** presents those events and human controls; it does not make an agent result authoritative. **Keycloak** supplies development identity, and **PostgreSQL** holds the governed room record. Versioned contract artifacts define the room interface and are pinned by the relevant consumers; contracts are not a running service.

The **memory engine** currently receives committed events through private mediated ingestion and proves room-scoped graph and provenance behavior in memory. It does not read the gateway database, operate an active facilitator, or store derived memory durably. The **agent gateway** receives task-scoped authorized context from the room gateway, calls one pinned deterministic A2A reference agent, and returns validated task updates. Neither the agent gateway nor the reference agent can change active decisions or directly access room storage. The local egress owner constrains their network access. See the [platform specification](https://github.com/thoughtkhoral/thought-khoral-platform/blob/main/.ai/specs/what/local-mvp.md) and [agent gateway design](https://github.com/thoughtkhoral/thought-khoral-agent-gateway/blob/main/.ai/specs/how/a2a-agent-gateway-foundation.md).

## How a controlled agent task moves through the system

The following describes the retained deterministic A2A path. The
[controlled room v2 design](../.ai/specs/how/controlled-multi-agent-mvp.md)
adds the Brief Agent and an opt-in Reference Agent summary path. The room
gateway decides admission, constructs the task packet and allocates any
one-hop child. The agent gateway uses task-bound receipts to recover
interrupted work. [Packaged rehearsal](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/docs/room-v2-rehearsal-2026-12-08.md)

1. A human enters a room and requests one of the reference agent's two allowed skills.
2. The room gateway authenticates the request, creates a durable task, and assembles an expiring context packet from history visible to both the requester and the agent.
3. The agent gateway invokes the pinned A2A agent and receives status and a result.
4. The room gateway validates task identity, context revision, citations, lease, and lifecycle state before persisting normalized updates.
5. The UI renders the persisted progress and cited result. A separate human decision action would be required to change active room context.

This flow is governed by [decision 007](../.ai/specs/decisions/007-a2a-agent-gateway-foundation.md). The earlier `@action-items` mention path runs inside the room gateway and is separate from this A2A path.

## Opt-in Codex conversation POC

The separate [approved Codex design](../.ai/specs/how/codex-chat-agent.md) adds
an explicitly addressed, independently operated worker behind the agent gateway.
The room gateway retains authorization and transcript storage; the worker owns
private native sessions/receipts and operator-supplied provider credentials. It
receives a room-wide authorized baseline followed by revision-bound deltas and
never reads room storage directly. The deterministic reference agent remains a
separate path. Codex does not use the memory-engine proof or a mounted repository.

Native worker runtime and package-policy checks passed on AMD64 and ARM64 at
Rust 1.85.0 and 1.93.1. The provider-isolated v3 browser retry passed with two
fixture humans. The v1.1 contract is published and adopted by the broker and
workspace UI. Live provider and production verification remain open.
[Codex status guide](codex-conversation-status.md)

## Opt-in Pi text-turn candidate

The room gateway admits specific fixture humans, freezes the authorized room
transcript and persists one accepted reply. A dedicated mediator invokes the
Pi SDK worker with the frozen context. The Pi repo owns the worker image and
standalone test suite. The platform composes that image and its provider proxy
controls access to the model endpoint. The worker opens a fresh SDK session for
each turn, and the workspace renders the reply from the room event stream. Two
Keycloak fixture users verified shared replies and replay after reload with a
self-hosted model in the packaged workspace.
[Pi design](../.ai/specs/how/pi-room-integration.md)

## Possible future boundaries

The table describes design work under consideration, not a deployment plan or schedule. The [roadmap](roadmap.md) tracks the next approval gate for each capability.

| Area | Possible change | What must be specified first |
| --- | --- | --- |
| Goals and related decisions | First-class goals advanced by many decisions; shared decisions across goals; goal dependencies. Today's `/decisions` workflow remains the MVP stand-in until approved. | Goal identity, decision linkage, dependency rules, authorization, replay, and migration from current decision rows. |
| Domain and general-thinker agents | Admit domain experts and general thinkers (harness/model capacity) alongside task/skill runners; keep reference integrations for demos. | Admission, identity, capability disclosure, context packets, and human-authority boundaries. |
| Standards-based skills | Ask admitted agents to execute portable skills (for example [Agent Skills](https://agentskills.io/home)) with allowed room decisions, context, and history as inputs—rather than inventing many platform-native agents. | Skill contract, room-context binding, citations, isolation, and compatibility with pinned reference skills. |
| Room memory | Cognee-backed extraction and durable, room-partitioned facts and lineage; a later memory implementation could submit draft candidates through the gateway-owned facilitator port. | Compatibility and license evidence, storage and migration design, provenance and failure behavior, and a facilitator activation plan. Human approval remains required for active decisions. |
| External agents and tools | Separately admitted remote A2A agents and possible MCP integration through the agent gateway. | Admission and trust, identity, isolation, tool policy, egress, contracts, and recovery. The pinned local reference agent does not establish open admission. |
| General agent context | Compact or retrieval-based packets beyond the default reference agent's full authorized-history packet. Codex already has its separately approved baseline/delta conversation profile. | Revision, cache, revocation, expiry, citation, and compatibility semantics that preserve authorization and reconstructable provenance. |
| Production platform | An OpenShift deployment with production identity, networking, storage, observability, and recovery. | Workload identity, mutual TLS, capacity, failure targets, storage, and operational validation. Rootless Compose and Kubernetes manifest validation are local development evidence only. |
| Project and topic structure | Parent project or topic scope around rooms. | User need, identifiers, migrations, authorization inheritance, memory partitioning, and replay rules. The current memory POC treats a room as one conversation. |

The [architecture evolution brief](../.ai/specs/how/architecture-evolution.md) records these decision gates. Candidate technologies in the approved solution direction are evaluation inputs, not a selected future stack. Any later design must preserve the room gateway's authority over active decisions and the mediated disclosure of room context.
