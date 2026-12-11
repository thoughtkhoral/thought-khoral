# Pi shared-room integration

**Status:** The workspace, broker, mediator and Pi SDK worker passed the
two-human browser fixture using synthetic identities and a loopback mock. The
opt-in proxy passed isolated IPv4 and IPv6 runtime checks against a TLS mock.
The packaged profile passed two live turns against a self-hosted model with two Keycloak fixture
identities, shared replies and replay after reload.
[Implementation plan](pi-room-integration-plan.md) · [Pi spike results](../../../docs/pi-self-hosted-model-spike-2026-12-01.md)

## First slice

Admit one locally configured Pi participant to a dedicated fixture room. A human
with chat and agent-invocation permission can select Pi or use its canonical
direct mention in a room-wide message. Pi returns one room-wide text reply,
attributed to Pi, through the normal room event stream. A second human can
continue from the authorized room transcript, including the first Pi reply,
after reload or ordinary worker restart.

Pi uses a fresh in-memory SDK session for each turn. The broker's transcript
is the shared history. The first slice uses one operator-pinned self-hosted
model. Model controls, thread reset,
context telemetry, tools, and remote enrollment are deferred.

## Repository ownership

`thought-khoral-pi-agent` owns the SDK implementation, dependency lock,
contract vendor, standalone fixtures and Containerfile. It can be built and
tested independently. `thought-khoral-platform` consumes its reviewed image
through `THOUGHT_KHORAL_PI_WORKER_IMAGE` and owns Compose orchestration,
recipient credential mounts, provider proxy, network isolation and composed
verification. The composed source fixture uses an explicit worker checkout.
The original platform-bundled candidate remains in Git history as the source
of the earlier mock evidence.

## Contract choice

Use an additive, versioned profile for a broker-supplied transcript and a
text result. Reuse room authorization, workload authentication, ordered room
events, and the existing durable request and publication patterns. Give Pi its
own participant identity, local admission record and worker credential. A browser
can select only a broker-admitted participant. The operator owns endpoint
configuration.

The existing conversation schema already expresses an agent UUID and optional
settings, but migration 0006 constrains conversation rows to the Codex UUID.
Context freezing, claim routing, and browser submission also bind Codex directly.
Generalizing the Codex profile in the first slice would couple Pi to Codex's
native acknowledgement and delta rules. The deterministic task path has a
different timer, result contract and context boundary. A small additive profile
lets both existing paths preserve their contracts while Pi exercises the room
integration. [Current storage constraint](https://github.com/thoughtkhoral/thought-khoral-room-gateway/blob/main/migrations/0006_agent_conversations.sql) · [Mediation](https://github.com/thoughtkhoral/thought-khoral-agent-gateway/blob/main/src/conversation_dispatcher.rs) · [Composer routing](https://github.com/thoughtkhoral/thought-khoral-workspace-ui/blob/main/src/features/room/MentionComposer.tsx)

## Ownership and data flow

| Owner | Responsibility |
| --- | --- |
| Contracts | Define submission, frozen context, terminal result and receipt fixtures. Bind each result to room, participant, task and context digest. Include expiry, size bounds and the exact trigger event. |
| Room gateway | Recheck membership, invocation permission and local admission under the room lock. Atomically reserve the task and append the human's prompt. Freeze a bounded, ordered room-wide transcript through that event. Exclude targeted, cross-room, and no-longer-authorized content. Include a decision only if its sources pass the same filter. Include the trigger once. Reject oversized context explicitly. Recheck task authority at dispatch and before publishing the result. |
| Agent gateway | Mediate an authenticated invocation to the pinned Pi worker. Claim only Pi tasks and validate the request and receipt binding. Treat worker failures as task results. |
| Pi worker | Pin the SDK and model. Use a fresh in-memory session, disabled tools, and explicit resources. Check the earlier of the task, lease and authorization deadlines. Keep minimal durable task receipts so identical retries recover a known result. On restart, mark uncertain in-flight work interrupted. |
| Workspace UI | Expose Pi only when the broker admits it. Retain targeted or rejected drafts. Render the reply from the room event and use the task view for progress and failure. |
| Platform | Package the worker as an opt-in non-root service with separate state and credentials. Enforce default-deny IPv4 and IPv6 egress so the worker reaches only a dedicated provider proxy and approved return flows. The proxy alone holds the provider credential and forwards the configured HTTPS Chat Completions endpoint with TLS verification, redirects disabled, and a bounded request. Verify the running namespace and shutdown. |

An exact browser retry returns the original reservation. Concurrent triggers in
one room return a busy result and preserve the later draft. The broker publishes
one reply event in the transaction that marks the task complete. Identical
terminal submissions return the existing reply ID. A mismatched, late or
unauthorized result publishes no reply. After an uncertain provider call, the
task ends as interrupted and a human can submit an explicit new turn.

## Acceptance sequence

1. **Contract and broker.** Validate good and malformed fixtures. Verify the
   disabled path, two humans in one fixture room, atomic reservation and
   request replay, busy behavior, authority loss, transcript bounds, and
   rejection of wrong-room or conflicting receipts. Show that ordinary chat,
   quoted mentions, agent replies, and private delivery never reserve a Pi task.
2. **Worker and mediator.** Use a scripted loopback provider. Inspect the
   ordered transcript through the trigger and search for distinct targeted
   and cross-room canaries. Verify one finalized reply, provider failure,
   timeout, lost acknowledgement, and restart with an uncertain in-flight task.
   Verify duplicate completion and ordinary restart with a durable receipt.
3. **Browser and runtime.** In a disposable stack, use two independent human
   sessions to exercise explicit Pi invocation, private-delivery refusal, one
   visible Pi reply, continuation, and reload. Verify actual namespace routes,
   proxy reachability and denial of direct or alternate provider destinations.
   Run the existing Codex and Reference Agent regression suites.
4. **Live fixture turn.** In a separately approved isolated window, send only
   scripted fixture-room content to the pinned self-hosted model endpoint. Verify one Pi
   reply per accepted turn, record provider and reply provenance, and verify
   opt-in shutdown and base recovery. Product-room content and runtime release
   require their own review.
