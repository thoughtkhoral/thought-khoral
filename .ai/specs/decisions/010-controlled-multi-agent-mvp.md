# 010 — Controlled multi-agent collaboration in the MVP

## Status

The maintainer confirmed MVP scope and approved the [detailed design and proposed interfaces](../how/controlled-multi-agent-mvp.md) on 2026-12-04. The [implementation plan](../how/controlled-multi-agent-mvp-implementation-plan.md) records the release order and verification gates.

## Decision

The MVP will demonstrate at least two authenticated humans and two platform-controlled agents collaborating in one room. Bring Your Own Agent (BYOA) guides how these agents are integrated. Each agent can be developed, released, deployed, and configured independently and participates through versioned, platform-mediated interfaces. The platform operator controls admission for the MVP. General onboarding of user-supplied or externally hosted agents is deferred.

The demonstration covers both interaction paths. A human can invoke one agent using authorized room context that includes another agent's prior output. An admitted agent can also explicitly request a bounded task from another admitted agent through the platform. The room gateway remains authoritative for room access, context disclosure, event persistence, and human decision transitions. The agent gateway mediates workload requests and results.

## Relationship to earlier decisions

Decisions [006](006-agent-task-dispatch.md) and [007](007-a2a-agent-gateway-foundation.md) describe the original deterministic paths. Their invocation rules and compatibility guarantees continue to govern those paths. The explicit agent-to-agent task request is an additive MVP capability with its own authorization. Ordinary messages, mentions, and replies gain no new task-triggering behavior.

[Decision 009](009-codex-chat-agent.md) establishes the independent agent integration boundary. The [multi-agent MVP requirements](../what/multi-agent-mvp.md) apply that direction across controlled agents.
