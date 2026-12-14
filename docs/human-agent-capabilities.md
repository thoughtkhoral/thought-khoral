# Human and agent capabilities

> **Documentation draft.** Derived from
> [open-source documentation criterion 15](../.ai/specs/what/open-source-documentation.md#acceptance-criteria),
> the approved room, agent, and decision specifications, and the
> [capability roadmap](roadmap.md). This checklist invents no new product claims.

**Product rule:** Only a human transition makes a decision active. Agents may
inform a draft or result; they cannot activate, revise, or delete authoritative
room context. See
[decision 008](../.ai/specs/decisions/008-slash-decisions-and-facilitator-boundary.md).

This page answers *who may do what* and *what is available now* for the current
reference integrations. For the conference-room ambition (goals, domain and
general-thinker agents, standards-based skills) and how to contribute ideas, see
[concept and engagement](concept-and-engagement.md). This page does not replace
the [compatibility matrix](compatibility-matrix.md) (contracts and components)
or the [roadmap](roadmap.md) (system gates). For how to run a path, use the
[usage examples](usage-examples.md) and [demo readiness](demo-readiness.md)
guides.

## Availability labels

| Label | Meaning |
| --- | --- |
| **Now (base)** | Available on the default local MVP (`compose.yaml`, port `8082`). |
| **Now (opt-in)** | Available on a named opt-in profile (room v2, Pi, or Codex). |
| **Partial / gated** | Path exists; ordinary demos may narrate evidence, and acceptance or a joint rehearsal remains open. |
| **Planned** | Roadmap direction; not a release promise. |
| **Deferred / out of scope** | Explicitly deferred or excluded from current authority. |

## Human tasks

| Task | What a human can do | Availability | Notes |
| --- | --- | --- | --- |
| Enter a room | Sign in with a development identity and explicitly enter a room UUID. | Now (base) | Fresh UUID recommended when the preserved volume may already hold sample-room history. |
| Room-wide messaging | Post messages visible to all room participants. | Now (base) | Ordered live delivery and replay. |
| Targeted messaging | Address selected roster participants; content is withheld from others. | Now (base) | `@allhumans` / `@allagents` aliases available; messages to `@allagents` remain visible to humans for supervision. |
| Create / confirm / edit / dismiss decisions | Use `/decisions` to draft and transition decisions. | Now (base) | Confirmed decisions appear in active collective memory. |
| Delete current decision row | Remove the current decision while retaining an immutable audit event. | Now (base) | Chat prefix `Decision:` does not create drafts. |
| Invoke Action Items Agent | Send a room-wide `@action-items` message with an explicitly formatted item. | Now (base) | Targeted, alias-only, or agent-authored messages do not start this agent. |
| Invoke Reference Agent skills | Explicitly start `summarize-context` or `extract-action-items`. | Now (base) | Requires `thought-khoral-agent-gateway` running when the shared dispatcher was stopped. |
| Publish / cite / delegate briefs | Use Brief and Reference Agents on the room v2 profile. | Now (opt-in) | Ports `18080`–`18082`; stop colliding Compose projects first. |
| Address Pi for a shared text turn | Select Pi or `@pi-agent` and continue a shared reply thread. | Now (opt-in) | Inactive on base; packaged live fixture passed. Combined Pi + Action Items rehearsal open. |
| Address Codex conversation | Explicitly address Codex with shared continuation, model/effort controls, and New thread. | Partial / gated | Inactive on base; narrate live record for ordinary demos. Hardened-image live packet and aggregate Task 9 remain open. |
| Inspect citations and replay | Follow cited sources and reload authorized history. | Now (base) | Replay respects targeted-audience rules. |
| Inspect memory-engine proof | Developer inspection of private ingestion and in-memory provenance. | Now (base) | Active collective memory still shows only human-confirmed decisions. |
| Admit a remote or BYO agent | Onboard an externally hosted or user-supplied agent. | Deferred / out of scope | Needs approved admission, isolation, trust, and contract specs. |

## Agent tasks

| Agent | Invoke path | Context / write surface | Availability | Cannot |
| --- | --- | --- | --- | --- |
| Action Items | Room-wide human `@action-items` with an explicit formatted item | Sees authorized room-wide context for that invocation; writes task progress and a structured result | Now (base) | Infer missing fields; activate decisions; read the room database; start from targeted-only or agent-authored messages |
| Reference Agent | Human-selected `summarize-context` or `extract-action-items` | Receives a time-limited context packet visible to both requester and agent; writes cited task results | Now (base) | See hidden targeted messages outside the packet; change decisions; use a model or arbitrary tools; admit itself |
| Brief Agent | Human-selected `publish-brief` or `request-summary` (room v2) | Publishes a room-wide brief or requests a one-hop Reference Agent summary with attribution | Now (opt-in) | Bypass room gateway authority; activate decisions; exceed one-hop delegation |
| Pi | Human selector or `@pi-agent` text turn | Shared room reply events; self-hosted model behind a dedicated worker | Now (opt-in) | Activate decisions; read room storage; run as the base-stack default |
| Codex | Explicit conversation addressing under the Codex profile | Authorized room-wide history for the conversation; shared replies and settings when admitted | Partial / gated | Connect to room storage; use the memory-engine proof; self-admit; treat gated live packets as ordinary click-paths |
| External / MCP agents | Not admitted | — | Deferred / out of scope | Remote A2A/MCP admission is deferred pending approved specifications |
| Any agent (authority) | — | May inform drafts or results only | — | Activate, revise, or delete authoritative decisions; hold decision-transition authority |

## Planned and deferred (non-agent authority)

| Capability | Availability | Notes |
| --- | --- | --- |
| First-class goals (many decisions per goal; shared decisions; goal dependencies) | Planned | Today's `/decisions` is the MVP stand-in. Requires approved goal-model specs. |
| Domain expert and general-thinker agent roster | Planned | Direction beyond task-bound reference agents; harness/model participants (Pi/Codex) are early proofs only. |
| Standards-based skill execution (for example Agent Skills) with room context as input | Planned | Preferred over inventing many platform-native agents; not shipped admission. |
| Memory-derived decision drafts | Planned | A future facilitator may propose drafts; human approval remains required to activate context. |
| Durable room memory / Cognee | Deferred / out of scope | Keep separately designed and approved from the in-memory proof. |
| Pi and Codex in the same room | Partial / gated | Each has isolated evidence; combined profile and joint rehearsal remain open. |
| Pi with Action Items | Partial / gated | Combined sequence still needs rehearsal. |
| Open remote / BYO agent admission and MCP | Deferred / out of scope | Approve admission, isolation, trust, and contracts first. |
| Production deployment | Deferred / out of scope | Local Compose and Kubernetes manifest validation are not a production claim. |

## Related pages

- [Concept and engagement](concept-and-engagement.md) — conference-room ambition and idea contribution
- [Capability roadmap](roadmap.md) — system status and next gates
- [Usage examples](usage-examples.md) — walkthroughs
- [Demo readiness](demo-readiness.md) — live vs narrate vs open rehearsal
- [Compatibility matrix](compatibility-matrix.md) — contract and component boundaries
- [Project overview](project-overview.md) — product intent and today’s MVP prose
