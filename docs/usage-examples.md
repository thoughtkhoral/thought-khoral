# ThoughtKhoral usage examples

> **Documentation draft.** These illustrative examples are derived from the draft [usage scenarios](../.ai/specs/what/usage-scenarios.md) and the [approved specifications](../.ai/specs/README.md). Alice, Bob, and the room content are examples. These steps describe the local MVP, not a hosted service.

## Before you begin

Start the development stack using the [platform instructions](https://github.com/thoughtkhoral/thought-khoral-platform/blob/main/README.md#start-and-verify). Open the workspace, sign in with a local development identity, and explicitly enter a valid room UUID. The platform README lists its local fixture identities and a sample room ID. A suggested room in the URL can prefill the entry control; it does not join the room for you. Have a second human enter the same room to see shared events.

## Multi-human demo paths

Use two development identities in separate browser sessions and enter the
same fixture room. Each participant should see the other person's room-wide
message and the agent results.

| Demo | What to rehearse | Readiness |
| --- | --- | --- |
| Two humans, Brief and Reference Agents | Publish a room-wide brief, request a cited summary, then delegate a second summary through the Brief Agent. | The December 8 opt-in room v2 rehearsal passed with two Keycloak users. [Results](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/docs/room-v2-rehearsal-2026-12-08.md) |
| Two humans, Action Items and Reference Agent | Alice sends the formatted `@action-items` message. Bob starts `summarize-context` through the Reference Agent controls. Both inspect the task results and citations. | The two paths are implemented. On December 1 UTC, the Reference Agent was healthy and its dispatcher was stopped. Restore the base dispatcher before rehearsal. |
| Two humans, Pi and Action Items | Alice selects Pi and requests a summary. Bob adds one fact and asks `@pi-agent` to revise it. Alice then posts a formatted `@action-items` item. Both see the persisted Pi replies and the Action Items result. | The packaged Pi browser check passed with Keycloak and a live self-hosted model. Rehearse this combined sequence. |
| Two humans, Pi and Codex | Alternate explicitly addressed turns to each model agent and confirm that both humans see each reply in the shared transcript. | Open. Verify a combined profile that serves both same-origin APIs, both agents' admissions, and live turns from the same fixture room. |

[Workspace demo checkpoint](../.ai/specs/how/workspace-state.md#demo-readiness) · [Pi Task 4](../.ai/specs/how/pi-room-integration-plan.md#task-4--live-fixture-acceptance) · [Codex live matrix](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md#task-4-separately-reviewed-live-window-and-acceptance)

## Room v2 briefs and delegation

Start the [opt-in Compose profile](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/README.md#room-v2-rehearsal) and enter the printed fixture room
in two Keycloak browser sessions.

1. Alice selects the Brief Agent and `publish-brief`. Both humans can read
   the published brief. Its result card shows the brief event ID.
2. Bob selects the Reference Agent and `summarize-context`. He enters only
   the brief event ID. The result cites the brief and the citation focuses it.
3. Alice selects the Brief Agent and `request-summary` with the same ID.
   Both people see the linked Reference Agent child and its attributed result
   before and after reloading.

[Rehearsal record](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/docs/room-v2-rehearsal-2026-12-08.md)

## Example 1: Record a decision after discussion

Alice and Bob discuss a release plan in room-wide chat. Alice enters `/decisions`, chooses Create, and drafts a decision such as “Publish the beta to the pilot group first.” The command opens local controls; it is not posted as chat. A human then reviews the draft and selects Confirm, Edit, or Dismiss. A confirmed decision appears in active collective memory, while an unconfirmed draft does not.

If the choice is later withdrawn, a human can delete its current row. The room retains an immutable audit event for that deletion. Typing a message beginning `Decision:` does not create a draft. The [decision workflow](https://github.com/thoughtkhoral/thought-khoral-workspace-ui/blob/main/README.md#decision-workflow) and [governance decision](../.ai/specs/decisions/008-slash-decisions-and-facilitator-boundary.md) define the exact boundary.

## Example 2: Send a message to selected participants

Alice types `@` and selects known people or agents from the room roster. She chooses **Mentioned participants only** before sending. The room gateway resolves and persists the audience, including Alice. Those recipients can see the message live and on replay; others cannot see its content. The transcript identifies the targeted delivery.

The fixed `@allhumans` and `@allagents` aliases are available. Messages to `@allagents` are also visible to all humans for supervision. An agent task receives a targeted message in its context only if both the invoking human and that agent are allowed to see it. See [message delivery](../.ai/specs/how/message-mentions-and-delivery.md).

## Example 3: Extract a clearly written action item

Alice sends a **room-wide** message that directly mentions `@action-items` and contains an explicit item, for example:

```text
@action-items
- Prepare release notes | owner: Alice | due: Friday
```

The room displays one task linked to Alice's message, with queued, running, and terminal state followed by a structured result. The deterministic agent extracts only the formatted item; it does not infer missing owners or dates. A targeted message, an alias mention, or an agent-authored message does not start this agent. It cannot update active decisions. See the [task participation specification](../.ai/specs/what/agent-task-participation.md).

## Example 4: Request a cited summary from the local reference agent

Bob explicitly selects the pinned local reference agent and starts `summarize-context`. The room gateway assembles a time-limited snapshot of ordered room history visible to both Bob and the agent, plus active decisions and source IDs. The room displays persisted task progress and a deterministic summary with citations. Bob can use those citations to inspect the sources behind the result.

The second permitted skill, `extract-action-items`, extracts explicitly formatted items and cites the source message. Neither skill uses a model or arbitrary tools. The agent cannot see hidden targeted messages, read the room database, or confirm decisions. This local reference path does not admit a user-supplied remote agent. See the [agent gateway specification](https://github.com/thoughtkhoral/thought-khoral-agent-gateway/blob/main/.ai/specs/what/a2a-agent-gateway-foundation.md).

## Developer example: Inspect the memory proof

Committed room events can reach the memory engine through private authenticated ingestion. Its current proof builds room-scoped in-memory graph facts and provenance. A developer can follow the [memory-engine verification record](https://github.com/thoughtkhoral/thought-khoral-memory-engine/blob/main/docs/poc-verification.md) to inspect the proof. The room's active collective-memory view still shows only human-approved active decisions. Cognee-backed extraction, durable storage, and memory-derived decision drafts remain deferred.

## Developer example: inspect prepared Codex acceptance

The v1.1 artifact is published, and released broker/UI consumers plus a guarded
packaged profile are integrated into canonical mains. Use the [workspace guide](workspace-status.md)
to select the platform runner and exact frozen component source snapshots. Its offline
profile/guard tests need no provider call; its live mode still requires reviewed
activation and a private configured operator packet. These are developer
verification steps, not an already-running hosted Codex experience.
