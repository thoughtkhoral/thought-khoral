# ThoughtKhoral

ThoughtKhoral is building a **conference-room** style workspace where **many
humans and many agents** collaborate to **define goal(s)** and figure out how
to meet them—while humans retain authority over what becomes normative room
context.

This repository is the cross-project governance and documentation home for the
ThoughtKhoral organization. Runtime components live in independently versioned
repositories.

## Why this exists

The high-level problem is active **many-to-many** collaboration: people and
agents together in one room, not one human chatting with one assistant. Goals
are meant to be advanced by many decisions (some shared across goals; some
goals depending on others). Agents may be domain experts, general thinkers
(harness and model as group capacity), or skill runners that execute portable
skills with allowed room context as input. **Reference integrations** support
demos; the platform prefers room rules plus admitted agents and standards-based
skills over inventing a large agent catalog.

Read the [concept and engagement](docs/concept-and-engagement.md) orientation
for ambition versus current proof, and for how to contribute **ideas through
issues** (you do not need to write code). See also the
[project overview](docs/project-overview.md).

## What can be demonstrated

Start with the [demo runbook and known limits](docs/demo-readiness.md). It
is derived from the
[workspace demo readiness](.ai/specs/how/workspace-state.md#demo-readiness)
specification and covers the base stack plus separate agent fixtures. These
are **reference** paths that prove pieces of the room pattern—not the full
conference-room ambition. For authority and availability labels, see
[human and agent capabilities](docs/human-agent-capabilities.md).

- **Two humans in a shared room (base `compose.yaml`, port `8082`).** Sign in
  from cookie-isolated sessions, join the same freshly minted room, exchange
  room-wide and targeted messages, and reload to see the history each
  participant is authorized to view. Use `/decisions` to show how a human
  confirms a decision and makes it visible in active collective memory.
  [Room walkthroughs](docs/usage-examples.md)
- **Two humans continuing a conversation with Pi (`compose.pi.yaml`; inactive
  on the base stack).** One person starts a turn with the Pi selector. The
  other addresses `@pi-agent` and asks about an earlier room message. In the
  packaged browser fixture with a live self-hosted model, both users saw each
  reply exactly once, including after reload. Ordinary demos narrate that
  record or follow the [Pi operator guide](https://github.com/thoughtkhoral/thought-khoral-platform/blob/main/docs/pi-local.md)
  with private inputs; the combined Pi and Action Items rehearsal remains open.
  [Pi live fixture](.ai/specs/how/pi-room-integration-plan.md#accepted-live-fixture-on-december-1-2026)
- **Shared Codex session controls (Codex packaged profile; inactive on the
  base stack).** Synthetic UI tests cover two humans continuing a shared agent
  thread, acknowledging a fresh-thread reset, and restoring the session after
  reload. The provider-isolated browser run verified room access, delivery
  rules, and session defaults with two fixture humans. A separate supervised
  live fixture demonstrated restart continuation, model switching, and a fresh
  thread with defaults restored. The rebuilt images have provider-free package
  evidence. Ordinary demos narrate the live record; a live window on hardened
  images still needs a reviewed packet.
  [Synthetic UI tests](.ai/specs/how/codex-room-conversations-implementation-plan.md#task-7-execution-evidence--2026-10-06) · [Live record](docs/codex-conversation-status.md#task-9-live-model-switch--2026-12-11)
- **Two humans working with the Brief and Reference Agents (room v2 profile,
  port `18082`).** Alice publishes a brief. Bob requests a summary by event ID
  and follows the citation back to the brief. Alice then asks the Brief Agent
  to delegate a second summary to the Reference Agent. The December 8 packaged
  rehearsal verified attribution, privacy, retry deduplication, and ordered
  replay in both browsers. Requires free overlay ports and the pinned rehearsal
  images.
  [Room v2 walkthrough](docs/usage-examples.md#room-v2-briefs-and-delegation) · [Rehearsal record](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/docs/room-v2-rehearsal-2026-12-08.md)

## Current implementation status

Generated 2026-12-14

- **Governed room.** The local MVP implements authenticated real-time chat and
  replay, participant mentions, targeted delivery, and human-controlled
  decision creation, editing, confirmation, dismissal, and audited deletion.
  The in-process Action Items Agent and pinned A2A Reference Agent implement
  deterministic tasks. [Workspace status](docs/workspace-status.md#implementation-status)
- **Controlled room v2.** The room v2 contract is published, and the
  component implementations passed the two-human local Compose rehearsal.
  [Implementation plan](.ai/specs/how/controlled-multi-agent-mvp-implementation-plan.md)
- **Codex.** Conversation v1.1.0 is published, and the released-defaults
  consumers and opt-in acceptance profile are integrated. The December 11
  live fixture passed on the earlier package. A new live run for the hardened
  images, aggregate Task 9 acceptance, and production verification remain open.
  [Codex cross-project status](docs/codex-conversation-status.md)
- **Pi.** The independent Pi SDK worker ran two live turns in a local packaged
  fixture on December 1. The room integration uses the recorded candidate
  branches and image pins.
  [Pi room design](.ai/specs/how/pi-room-integration.md) · [Source and evidence map](.ai/specs/how/workspace-state.md)
- **Room-scoped memory.** The incubating proof implements private event
  ingestion and in-memory provenance. Durable storage, Cognee integration,
  and memory-derived decision drafts remain deferred.
  [Memory proof](docs/usage-examples.md#developer-example-inspect-the-memory-proof)
- **Goals and open skill admission.** First-class goals (shared decisions, goal
  dependencies) and standards-based skill admission are **direction** only;
  not shipped runtime. See [concept and engagement](docs/concept-and-engagement.md)
  and [roadmap](docs/roadmap.md).

## Start here

**Concept and ideas**

- [Concept and engagement](docs/concept-and-engagement.md) — problem, ambition, how to contribute ideas
- [Project overview](docs/project-overview.md)
- [Human and agent capability checklist](docs/human-agent-capabilities.md)
- [Contribution guide (issue-first)](https://github.com/thoughtkhoral/.github/blob/main/CONTRIBUTING.md)
- [Repository map](docs/repository-map.md)

**Try a demo**

- [Demo readiness](docs/demo-readiness.md)
- [Usage examples](docs/usage-examples.md)
- [Local MVP platform](https://github.com/thoughtkhoral/thought-khoral-platform)

**Product direction and structure**

- [Capability roadmap](docs/roadmap.md)
- [Architecture: current and possible future boundaries](docs/architecture.md)
- [Compatibility matrix](docs/compatibility-matrix.md)
- [Project specifications](.ai/specs/README.md)
- [Workspace documentation requirements](.ai/specs/what/open-source-documentation.md)

**Verify or resume work (operators)**

- [Current workspace status and exact source checkouts](docs/workspace-status.md)
- [Codex room conversations: cross-project status](docs/codex-conversation-status.md)
- [Pi room integration and live acceptance plan](.ai/specs/how/pi-room-integration-plan.md)
- [Individual project documentation and source contracts](docs/workspace-status.md#project-documentation)
- Dated Task 9 and resumption records remain under [`docs/`](docs/) (for example
  [acceptance resumption](docs/task9-acceptance-resumption-2026-11-30.md)); they
  are evidence trails, not the concept front door.

## Specification-first project

Accepted issues become the input to maintainer-authored specification changes.
Implementation and supporting documentation follow the approved specifications;
see the [specification index](.ai/specs/README.md) and the organization
[contribution policy](https://github.com/thoughtkhoral/.github/blob/main/CONTRIBUTING.md).
Clear idea issues are the preferred early contribution.
