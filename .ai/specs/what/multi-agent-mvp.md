# Multi-agent collaboration in one room

## Status

MVP requirements under [Decision 010](../decisions/010-controlled-multi-agent-mvp.md). The maintainer approved the [detailed design](../how/controlled-multi-agent-mvp.md) on 2026-12-04. The packaged two-human rehearsal passed on 2026-12-08 on the component review branches. It covered direct brief citation, one-hop delegation, retry deduplication, a denied targeted source, and retained room v1 operations. [Rehearsal record](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/docs/room-v2-rehearsal-2026-12-08.md)

## Scope

At least two authenticated humans and two separately deployed, platform-controlled agents participate in the same room. The operator admits each agent with a distinct workload identity and approved capabilities. Agents use versioned integration interfaces and can be released independently of the platform. General third-party enrollment is deferred.

## Acceptance criteria

1. Both humans can see and invoke the two admitted agents according to their room permissions. Both can see the authorized replies in order, with the responding agent identified, including after reload.
2. One human invokes Agent A. The other invokes Agent B, which uses Agent A's earlier authorized room output in its response. The demonstration checks that Agent B actually received and used that output through the room context supplied by the platform.
3. Agent A explicitly requests an approved task from Agent B through the platform. Agent B completes the task and returns a result through the mediated path. Both humans can inspect the authorized request and result with attribution to the requesting agent and the executing agent. The request and result are linked in the room record.
4. The platform enforces the source agent's authority, the target agent's admission and capabilities, and the room's disclosure policy. A denied request starts no target work and discloses no room context. Inputs or results outside the applicable audience stay outside both agents' context and the humans' views.
5. A retried request creates at most one target task. The platform bounds delegation so that a chain of agent requests terminates. Ordinary messages, mentions, and replies retain their existing trigger rules. Only humans can make a room decision authoritative.
