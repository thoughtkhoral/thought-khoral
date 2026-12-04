# Controlled multi-agent MVP design

## Status

The maintainer approved this design and the proposed interfaces on 2026-12-04
under [Decision 010](../decisions/010-controlled-multi-agent-mvp.md).
The [MVP requirements](../what/multi-agent-mvp.md) govern acceptance.
The [implementation plan](controlled-multi-agent-mvp-implementation-plan.md)
starts with the contract release candidate.

## Agents and admission

Use an opt-in local profile with two distinct workloads. The proposed Brief
Agent (Agent A) publishes a short room-wide brief from a human-supplied
fixture using its `publish-brief` skill. Its
separate `request-summary` skill issues one structured delegation request. The
existing A2A Reference Agent (Agent B) executes `summarize-context` and uses
Agent A's published brief when the platform supplies it in the context packet.
The Brief Agent has its own image, release pin, health check, workload
credential, and participant ID. Each agent can be upgraded independently
against its supported contract version.

The operator pins each workload's identity, room participant, transport and
version, endpoint, allowed rooms, and callable skills. The only delegation
grant is Brief Agent → Reference Agent → `summarize-context`, originating
from a human-invoked Brief Agent `request-summary` task. The parent skill and
the target skill must both be allowed for the initiating human in that room.
The workload credential and the gateway's active task binding establish the
source identity. Agent responses supply no room, requester, audience, or
credential overrides.

The room gateway manages authorization, task records, context and ordered
events. The agent gateway authenticates the workloads and translates their
responses. Both workers receive expiring task inputs through the agent gateway.
The two workers have no direct room API or database access. The retained
[human task dispatch](agent-task-dispatch.md) and
[mention and delivery rules](message-mentions-and-delivery.md) continue to apply.

## Proposed contracts

The contracts repository owns the schemas, valid and invalid fixtures, and
compatibility vectors for these two interfaces.

| Interface | Proposed wire surface |
| --- | --- |
| Room WebSocket subprotocol `n2n.room.v2` | Accepts retained v1 frames. Adds `agent.skill.invoke` with `contractVersion: n2n.room.v2`, the retained envelope's `requestId`, `roomId` and `occurredAt`, plus `agentId` (UUID), `skillId` (admitted skill), and `input` (1–8,000 characters). The gateway derives the human requester and returns the allocated `taskId`. An identical replay of the same request returns that ID. |
| Internal `agent-delegation.v1` | Agent A can attach one `delegation` object to a successful `request-summary` completion, with exactly `requestId` (UUID stable across retries), `targetAgentId` (UUID), `skillId` (`summarize-context` for the MVP), and `sourceEventId` (UUID of the selected brief in the parent packet). The agent gateway forwards it on the authenticated, lease-bound completion path. |

For v2 invocations the room gateway emits `agent.skill.requested` and then one
terminal `agent.skill.succeeded` or `agent.skill.failed` event. The payload
always carries `taskId`, `agentId` and `skillId`. Delegated events also carry
`parentTaskId`, `delegationRequestId` and `sourceEventId`. The request actor
is the initiating human for a direct invocation and the Brief Agent for a
delegation. The terminal actor is the executing agent. Success carries bounded
text and citation event IDs. Failure carries a bounded error code. Request
events expose neither raw invocation input nor the context packet. The UI
links the request and terminal event by `taskId` and shows the initiating and
executing participants.

An upgraded client explicitly negotiates v2. The gateway serves v1 frames to
existing clients and omits v2-only events in v1 live delivery and replay. Both
streams use the same durable event order and must tolerate sequence gaps.
Test a legacy reconnect after a v2-only tail, followed by a v1 event, to prove
that the client can resume without skipping or duplicating visible events.
Retained v1 envelopes, stored rows, and conversation APIs keep their current
meaning.

## Context and execution

1. A human invokes Agent A's `publish-brief` skill. The composer identifies
   the invocation input as material for a room-wide brief. The room gateway
   commits the task and publishes the completed brief as an agent-attributed
   result.
2. The other human invokes Agent B. The room gateway issues a task-bound,
   expiring packet with authorized events through a fixed high-water sequence.
   For the demo the invocation input for `summarize-context` is the canonical
   brief event ID. The Reference Agent's opt-in profile recognizes a
   `publish-brief` success event as a summarizable source alongside the
   retained message shape. Agent B reads and cites that event. The room
   gateway accepts citations only from the packet actually issued for the
   execution.
3. A human invokes Agent A's `request-summary` skill with the brief event ID.
   Agent A selects the brief from its authorized packet and submits the
   structured delegation.
   The room gateway validates the source lease, parent and human authority,
   operator grant, target admission, and the selected event. In one
   transaction it records the parent completion, accepted request, child task
   and the child's request event. A denied request produces no child row or
   child event and returns a stable denial code to the mediator. The parent
   may complete with its own independently validated result.
4. Before issuing the child packet the room gateway rechecks the grants and
   membership. It supplies only the selected room-wide brief and task
   metadata. Agent B returns a result through the existing mediated A2A path,
   with the bound child task ID carried across dispatch and redelivery. The
   room gateway rechecks authorization and the citations before publishing
   the terminal event. If authority was withdrawn after acceptance, the child
   closes with a content-free failure. Dispatch and result retries use the
   same child ID.

For the opt-in MVP skills, the packet sources and visible results are
room-wide. Keep targeted events out of these task packets, even when both
agents could individually read them. This keeps the request, output and
citations in an audience every room participant can inspect. A private,
foreign-room, non-brief, or absent source is rejected without disclosing
whether it exists. Rejected validation details, credentials, raw packets
and invocation inputs stay out of room events. Ordinary agent output,
mentions and replies gain no execution authority. Human decision transitions
remain on the existing decision path.

## Bounds and recovery

The room gateway allows one child per human-rooted parent task and one
delegation hop. A child cannot delegate, even when its worker has a grant in
another role. Each child uses the existing task lease and expiry model.
Store a unique delegation record for `(parentTaskId, requestId)` and enforce
the one-child limit for the parent in the same transaction. Bind the receipt
to the authenticated source and canonical request fields. Identical authorized
retries return the same receipt, including after parent completion. Changed
payload under the same key or a second key for the same parent is rejected
before another child can be allocated.

The target acknowledges and deduplicates execution using the durable child
ID before starting work. Recovery after a dispatch acknowledgement is lost
must recover that execution or its terminal receipt before attempting a new
dispatch. Duplicate terminal updates converge on one persisted terminal
event. Task results remain inert transcript data.

## Ownership and verification

1. **Contracts** release the reviewed schemas and fixtures first. Cover strict
   delegation shape, source and target attribution, task linkage and retained
   v1 encoding. Document subprotocol negotiation and consumer version pins.
2. **Room gateway** adds v2 negotiation, the admitted-skill path, transactional
   child creation, context filtering, result validation and v1 projection.
   Test revoked authority between acceptance and execution, identical and
   conflicting concurrent retries, private and foreign source IDs,
   unauthorized target skills, the one-hop limit, and human-only decisions.
3. **Agent gateway and workloads** add the Brief Agent and normalize its
   control field through the authenticated completion path. Verify distinct
   identities and release artifacts, target deduplication after lost
   acknowledgements, and no calls for denied requests.
4. **Workspace UI and platform** expose both admitted agents, render linked
   request/result cards, and assemble pinned releases in a disposable
   two-human profile. Existing clients must still operate on v1. The base
   profile must continue to pass its retained task and mention checks.

The integrated rehearsal uses two authenticated browser sessions and a fresh,
unpredictable fixture marker. Human 1 publishes it through the Brief Agent.
Human 2 asks the Reference Agent to summarize the specified brief without
including the marker in the invocation. Compare the target packet's brief
event ID with the result citation and verify the marker appears in the result.
Then run the explicit Brief Agent delegation and verify one child, matching
request/result IDs, correct actors, ordering, and the same authorized
transcript for both users after reload. Include a distinct targeted marker
and verify it is absent from captured agent packets and from the unauthorized
user's live and replay views. Record the producer artifacts and consumer
revisions alongside that evidence.
