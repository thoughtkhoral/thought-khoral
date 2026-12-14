# ThoughtKhoral product vision and intent

## Status

Draft synthesis for documentation. The approved solution architecture and decisions listed in the [specification index](../README.md#current-root-specifications) remain authoritative. The audience and outcome hypotheses below need product-owner validation before they become product commitments. Runtime behavior is authorized only by approved What, How, and Decision records—not by this draft alone.

## Vision

ThoughtKhoral aims to make a shared room where **many humans and many agents** collaborate the way people do in a traditional conference room: everyone present can interact to **define goal(s)** and **figure out how to meet them**. Conversation, agent contributions, and authoritative outcomes stay distinct so the group can return to what was agreed, where an agent result came from, and which information was visible to whom.

The human authority boundary remains a defining product rule: an agent result or derived fact can inform a decision but cannot activate or revise one. See [decision 008](../decisions/008-slash-decisions-and-facilitator-boundary.md).

The intended progression is from a locally controlled, auditable room with reference integrations toward richer goal structure, room memory, and separately admitted agents (including domain experts, general thinkers, and standards-based skill runners). Each new capability must preserve room authorization, provenance, and human authority. This is a direction, not a release promise; see the [architecture evolution brief](../how/architecture-evolution.md), [capability roadmap](../../../docs/roadmap.md), and [concept and engagement](../../../docs/concept-and-engagement.md).

## Problem and intended outcome

**High-level problem:** How do many people and many agents actively engage together to collaborate—set goals (including multiple related goals) and work out how to meet them—without losing trust, provenance, or human control of what becomes normative?

**Intended goal model (direction, not current runtime):**

- A **goal** is advanced by **many decisions**.
- Some **decisions may be shared** across goals.
- Some **goals may depend** on other goals.

Today's human `/decisions` workflow and active collective memory are the **current MVP mechanism** under that ambition. A first-class goal graph with shared decisions and goal dependencies is not yet an approved runtime feature.

**Intended agent participation (direction):**

| Kind | Role in the room |
| --- | --- |
| Domain experts | Contribute sales, marketing, engineering, or other discipline judgment while goals and decisions are formed. |
| General thinkers | Evaluate concepts, research, and challenge assumptions—using harness and model strengths as group capacity. |
| Skill runners | Execute portable skills (for example the open [Agent Skills](https://agentskills.io/home) pattern) where allowed room decisions, context, and history supply inputs—so the platform need not invent a large catalog of bespoke agent products. |

**Reference integrations** (deterministic task paths, Brief/Reference, Pi, Codex, and similar) are provided so demos can show the room pattern. They are examples, not the ceiling: broader admission plus standards-based skills is the preferred direction. Remote admission and MCP transport remain deferred until approved; see the [roadmap](../../../docs/roadmap.md).

The current design still gives conversation, task output, and decisions distinct places: ordered room events preserve what happened, agent-task events show requested work and cited results, and human transitions determine active decisions. These are design claims supported by the [governed room specification](https://github.com/thoughtkhoral/thought-khoral-room-gateway/blob/main/.ai/specs/what/mvp-room.md) and [A2A foundation specification](https://github.com/thoughtkhoral/thought-khoral-agent-gateway/blob/main/.ai/specs/what/a2a-agent-gateway-foundation.md); user benefit and demand have not yet been measured.

## Audience hypotheses

Primary documentation audience for promotion: people who may **buy into the concept**, share it, and contribute **clearly articulated ideas and refinements through issues**. Traditional code contribution is welcome when invited, but is not the primary recruitment target. Specs remain project memory; [decision 004](../decisions/004-contribution-and-change-management.md) keeps issues as the public entry point.

| Audience | Job | Current support |
| --- | --- | --- |
| Concept advocate / idea contributor | Understand the conference-room ambition, critique the goal and agent model, and file issues that refine direction. | Orientation docs, repository map, issue-first contribution guide. |
| Human participant | Discuss work, address participants, request an allowed agent skill or turn, and review results. | Authenticated room, message delivery, local deterministic tasks, opt-in Pi/Codex reference paths. |
| Human decision owner | Create and review draft decisions, confirm or edit authoritative context, dismiss drafts, and delete current rows while retaining audit history. | Human `/decisions` and governed transitions. There is no distinct decision-owner role in the MVP contract. First-class goals are not yet implemented. |
| Agent developer or platform operator | Integrate a controlled reference agent or inspect room, task, and deployment boundaries. | Pinned local reference integrations and local platform; open third-party admission is deferred. |

## Product principles

1. **Conference-room collaboration:** Optimize for many humans and many agents working together on shared goals, not one-human/one-assistant chat.
2. **Human authority:** Only a human transition makes a decision active; deletion retains an immutable audit event. See [decision 008](../decisions/008-slash-decisions-and-facilitator-boundary.md).
3. **Visible provenance:** Room events are ordered and replayable; controlled agent results cite sources in the authorized context packet. See [decision 007](../decisions/007-a2a-agent-gateway-foundation.md).
4. **Scoped disclosure:** Room delivery and agent context use the persisted audience and current authorization rules. A targeted message outside an actor's audience is excluded from its replay and context. See [message delivery](../how/message-mentions-and-delivery.md).
5. **Separate authority from execution:** The room gateway owns authorization, persistence, delivery, and active decisions. Agent and memory services receive mediated inputs and have no direct room database or decision-transition authority.
6. **Platform as room, not agent zoo:** Prefer admitted agents plus portable skills over inventing many platform-native agent products; ship reference integrations for demos.
7. **Incremental interoperability:** Local reference integrations demonstrate the boundary. Remote agents, MCP, production identity, and a shipped goal graph require their own approved specifications.

## Current proof and limits

The implemented local MVP includes explicit room entry, authenticated real-time messaging, authorized replay, mentions and targeted delivery, a human `/decisions` workflow, an in-process deterministic Action Items Agent, and a pinned deterministic A2A reference agent with `summarize-context` and `extract-action-items`. Opt-in room v2 adds Brief and Reference delegation proofs. Pi and Codex reference paths show model/harness participants in a shared room under separate profiles. The memory engine has an incubating in-memory graph and mediated-ingestion proof. It does not run Cognee, persist derived memory durably, or create live memory-derived decision drafts. There is no first-class goal object, shared decision-to-goal mapping, goal dependency graph, open Agent Skills admission, or general domain-agent roster in the approved runtime. The local Compose stack is a development environment, not a production distribution.

See the [concept and engagement](../../../docs/concept-and-engagement.md) orientation, [human and agent capability checklist](../../../docs/human-agent-capabilities.md), [roadmap status](../../../docs/roadmap.md), [memory-engine status](https://github.com/thoughtkhoral/thought-khoral-memory-engine/blob/main/README.md), and [platform status](https://github.com/thoughtkhoral/thought-khoral-platform/blob/main/README.md).

## Evidence needed to validate the vision

Before publishing claims about market fit or productivity, product owners should identify the priority audience and workflow, observe users completing the [usage scenarios](usage-scenarios.md), and record baseline and target measures. Candidate measures include whether participants can reconstruct why a decision is active, find the source of an agent result, recognize when a targeted message was withheld, and—once goals exist as a product object—whether the group can relate decisions to goals and goal dependencies. No adoption, time-saving, accuracy, or reliability target is established by the current specifications.

## Exclusions

This brief does not authorize new runtime behavior, assign a new contract role, ship a goal graph, claim open Agent Skills or remote agent admission, promise domain-agent rosters, project/topic memory, or production deployment. It frames documentation and issue intake; approved specifications remain required before implementation.
