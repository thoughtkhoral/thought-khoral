# Controlled multi-agent MVP implementation plan

> Execute each stage in its owning repository using the executing-plans
> workflow. Record the verified revision and dependency pins with the change.

**Goal** Deliver two authenticated humans collaborating with two independently
deployed agents in one room, including one mediated agent request.

**Architecture** The room gateway authorizes and persists tasks. The agent
gateway authenticates workers and mediates dispatch and results. The workspace
UI projects the authorized room stream.

**Stack** JSON Schema 2020-12 with Ajv, the Rust gateways and PostgreSQL,
React and Vitest, and local Podman Compose.

**Spec** [Approved controlled multi-agent design](controlled-multi-agent-mvp.md)
and [MVP acceptance criteria](../what/multi-agent-mvp.md).

## Constraints and source order

- Keep the v1 artifacts and retained wire shapes compatible. Test coexistence
  and replay before claiming the v2 migration safe.
- Only one child and one hop are allowed. Packets for these skills use
  room-wide sources. Human decision authority remains on the existing path.
- Fetch the owning repositories before implementation and compare their
  topic branches with the current `origin/main`. The local specification
  inputs at planning time are workspace `94ff402` plus the approved edits,
  contracts `b177c5f`, room gateway `b371597`, agent gateway `de7d643`,
  UI `bb35672` and platform `3919b6b`. These are planning references.
- Follow [Decision 004](../decisions/004-contribution-and-change-management.md)
  for public issue and PR traceability. The accepted contracts issue is
  [thoughtkhoral-contracts#3](https://github.com/thoughtkhoral/thought-khoral-contracts/issues/3).

## Task 1. Build the contracts candidate

Own this task in `thought-khoral-contracts`. Add
`schemas/room-v2/envelope.schema.json`, `schemas/room-v2/rpc.schema.json`,
`schemas/room-v2/room-event.schema.json`,
`schemas/agent-delegation-v1/delegation.schema.json`, fixtures under
`fixtures/room-v2/` and `fixtures/agent-delegation-v1/`, and
`test/multi-agent-mvp.test.mjs`. Update `package.json`,
`protocol.md` and `.ai/specs/how/implementation.md`. Update
`protocol.md` with a link to the v2 protocol section, leaving the existing
v1 method definitions intact. Use the exact fields and limits in the owning
repository's controlled multi-agent contract specification.

- [x] **1a. Add failing contract coverage.** Follow
  `test/room-text-turn.test.mjs` for strict Ajv and UUID/date-time
  format checks. Load valid and invalid fixtures from both new directories.
  Validate each retained RPC/event fixture through its v1 validator and
  verify that the v2 validator gives the same answer. Include:

  | Fixture | Expected result |
  | --- | --- |
  | v2 invocation with a UUID agent, a skill slug and an 8,000-character input | valid |
  | v2 invocation with a v1 envelope, empty/excess input, extra identity fields or a malformed timestamp | invalid |
  | direct request by a human, delegated request by an agent, success with citations and failure with code | valid |
  | delegated event with partial linkage, a human delegation actor, or raw context; a success with duplicate citation IDs | invalid |
  | delegation with the four approved fields and UUIDs | valid |
  | delegation with wrong skill, missing source, extra credential or room fields, or malformed ID | invalid |

  The focused validator can use the existing fixture test's Ajv setup. For
  example, with `validateDelegation` compiled from the delegation schema:

  ```js
  test('delegation accepts the named source and rejects scope overrides', () => {
    const delegation = {
      requestId: '3e8b48fb-4202-4f21-bb5f-1481ab080e70',
      targetAgentId: '74686f75-6768-746b-686f-72616c000003',
      skillId: 'summarize-context',
      sourceEventId: '186ad0dc-2c6a-4a14-8438-9645405e3506',
    };
    assert.equal(validateDelegation(delegation), true);
    assert.equal(validateDelegation({ ...delegation, roomId: delegation.requestId }), false);
  });
  ```

  Run `node --test test/multi-agent-mvp.test.mjs`. Expect a failure on
  the absent schema files before implementing them.
- [x] **1b. Implement the v2 wire document.** Compose each v2 schema as
  a `oneOf` with the retained v1 schema by its stable `$id` and a
  closed new variant. For RPC, the new variant is JSON-RPC 2.0
  `agent.skill.invoke` with `contractVersion: "n2n.room.v2"`,
  `requestId`, `roomId`, `occurredAt`, `agentId`, `skillId`,
  and `input`. The response success value contains the UUID `taskId`.
  Register the retained schemas and the shared v2 envelope with Ajv
  before compiling these references.
- [x] **1c. Implement the event and delegation definitions.** Use the
  retained persisted event envelope for `agent.skill.requested`,
  `agent.skill.succeeded` and `agent.skill.failed`. Require
  `taskId`, `agentId` and `skillId` in their payloads. Make
  `parentTaskId`, `delegationRequestId` and `sourceEventId` an
  all-or-none group. Apply the actor role constraints to each variant.
  Success carries `text` and UUID `citations`. Failure carries only
  a stable `code` alongside the common and linkage fields. Reuse the
  retained summary bounds of 1–8,000 characters and at most 100 unique
  citation UUIDs. Define the closed delegation object with
  `requestId`, `targetAgentId`, `skillId: "summarize-context"` and
  `sourceEventId`.
- [x] **1d. Specify compatibility and verify.** Record subprotocol
  negotiation, retained frames, v1 projection of versioned events,
  replay across hidden sequence gaps, and the producer/consumer version
  requirements in the protocol. Room permissions, actor identity equality,
  source authority and cross-event correlation are runtime assertions.
  Add the new test file to `npm test`. Run the focused test, then
  `npm test` and `git diff --check` in the contracts checkout.
- [x] **1e. Review and verify the local candidate.** The contracts source is
  `dc62294477dbcb0dfc6ad671911db7269d59c08a`. Its Git source archive
  `thoughtkhoral-multi-agent-contracts-dc62294.tar.gz` has SHA-256
  `a0fd477d00fff69431556adf51993b86c1ee00629cc43122d11f0ba3751be1f9`.
  The full contracts suite passed from source. All ten focused tests passed
  from the extracted archive, including checks against 32 retained v1
  fixtures.
- [x] **1f. Publish the reviewed contract release.** The
  [`n2n-room-v2.0.0` release](https://github.com/thoughtkhoral/thought-khoral-contracts/releases/tag/n2n-room-v2.0.0)
  tags the source commit in step 1e. The downloaded archive matched the
  SHA-256 in step 1e and all ten focused tests passed from that archive.
  Pin that asset for production-facing consumers.

## Task 2. Add room gateway support

Start with the published artifact from Task 1. The design is owned in
`thought-khoral-room-gateway/.ai/specs/how/implementation.md`. Extend
`src/protocol.rs`, `src/ws.rs`, `src/store.rs` and
`src/agent_service.rs`. Plan an additive `0009` migration after the
existing room-text-turn migration, adjusting the number if the current
main has advanced.

- [x] Extend protocol tests for v1 and v2 clients authenticating, subscribing,
  replaying a tail of v2-only events, and receiving the next v1 event once.
  Then implement v2 negotiation and one shared version filter for live
  delivery and replay. Exercise a database with existing v1 events.
- [x] Extend the task store tests with a human invoking each admitted skill,
  an unadmitted target, duplicate invocation IDs and a successful v2
  terminal event. Persist governed invocations with the existing task
  transaction and lease patterns. Verify all original v1 fixtures still pass.
- [x] Add concurrent delegation tests for identical retries, conflicting
  fields, a second ID for one parent, a child attempting to delegate,
  stale lease, unauthorized skill, private or foreign source and revoked
  authority. Consume `fixtures/room-v2/scenarios/delegation-bindings.json`
  from the contracts release for the duplicate and mismatched binding
  cases. Implement transactional request receipt and child allocation
  only after source, target and human authorization. Check that denied
  requests leave no child record or context issuance.
- [x] Add bounded room-wide packet and citation tests. Recheck admission
  at dispatch and before publishing results. Verify that terminal
  retries project one event and that agents cannot change room decisions.
  The room v2 pin, skill invocation, skill dispatch, replay, and
  authorization suites cover these paths against disposable PostgreSQL.

## Task 3. Add the workers and mediation

Use `thought-khoral-agent-gateway` and its
`.ai/specs/how/a2a-agent-gateway-foundation.md`. Use
`src/dispatcher.rs`, `src/a2a_adapter.rs` and
`src/reference_agent.rs` as the existing transport and dispatch seams.

- [x] Add fixture tests binding each worker response to its identity, its
  task and the configured skill. Implement a separate Brief Agent
  executable and independently pinned image. Its `publish-brief` returns
  the fixture, and its `request-summary` selects the requested brief ID
  from the packet and returns the single structured delegation.
- [x] Verify the Reference Agent reads the brief event in the supplied
  packet and cites it. Add the brief source handling in the opt-in profile.
  Confirm the retained A2A skills still behave as before.
- [x] Test lost dispatch acknowledgements and repeated terminal delivery.
  Carry the durable child task ID through worker execution deduplication,
  recovery and terminal recording. Verify a denied request causes zero
  target calls. The gateway suites passed with the Reference Agent server
  feature enabled. The Codex fixtures used isolated IPv6 loopback and the
  optional live Pi fixture was skipped.

## Task 4. Project the room transcript

Use `thought-khoral-workspace-ui` and its approved UI specification.
Start at `src/api.tsx`, `src/features/room/useRoomSocket.tsx`,
`AgentTaskComposer.tsx` and `ChatStream.tsx` in the room feature.

- [x] Add cases for v2 capability negotiation and v1 fallback in the room
  socket tests. Show skills from the admitted roster. Make room-wide brief
  visibility explicit in the composer for `publish-brief`.
- [x] Add fixtures for a delegated request and result, inversions or replay
  duplicates in arrival, failed terminal events, and v1-only transcripts.
  Render requesting and executing participants with the linked child
  record. Preserve authoritative server sequence order. Run
  `npm test` and `npm run build`.

## Task 5. Verify the packaged room

Use `thought-khoral-platform` and pin each worker and gateway in an opt-in
`compose.multi-agent.yaml` overlay. Use separate workload credentials and
isolated configuration. Keep the base Compose task checks.

- [x] Verify the retained v1 task, mention, and decision paths in the
  disposable profile. Check that the base Compose configuration still
  renders without room v2 credentials. Verify separate worker identities and
  independently selected images.
- [x] Run the approved browser rehearsal in a disposable profile with two
  authenticated humans. Publish a unique brief via Agent A and ask Agent B
  to summarize it by ID, keeping the marker out of the invocation text.
  Compare actual target inputs, citation and result. Repeat through the
  explicit delegation path. Verify one child, ordered attribution and
  replay in both browsers, plus a targeted marker absent from the
  unauthorized user and both workers. Record image digests, component
  revisions and acceptance observations against all five criteria.

## Verified review sources

| Owner | Verified source | Evidence |
| --- | --- | --- |
| Room gateway | `888a977` | Room v2 schemas, scoped roster, admitted claims, completion, and replay in disposable PostgreSQL. |
| Agent gateway | `f2d5fa8` | Authenticated worker startup, stable receipt recovery, and Reference Agent brief citation. |
| Workspace UI | `cb5c703` | Negotiation, admitted skills, ordered transcript, and delegation attribution. |
| Platform | `595fd84` | [Packaged browser rehearsal](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/docs/room-v2-rehearsal-2026-12-08.md) with exact image IDs and observations. |

The December 8 merge smoke test used a rebuilt UI image with the drawer
correction at `9c36a33` and the recorded broker, database, gateway, and
worker images. Their build inputs matched the component PRs. Two Keycloak
users verified ordered replay, brief citation, delegation, targeted-message
privacy, retry deduplication, and v1 fallback. The conversation and composer
were reachable with the drawer open or closed at 1280, 768, 390, and 320 px.
The test used the disposable configuration.

| Component | Merge to `main` |
| --- | --- |
| Room gateway | [`1f1ab35`](https://github.com/thoughtkhoral/thought-khoral-room-gateway/pull/3) |
| Agent gateway | [`96cad56`](https://github.com/thoughtkhoral/thought-khoral-agent-gateway/pull/3) |
| Workspace UI | [`e31688f`](https://github.com/thoughtkhoral/thought-khoral-workspace-ui/pull/3) |
| Platform | [`3170b90`](https://github.com/thoughtkhoral/thought-khoral-platform/pull/4) |
