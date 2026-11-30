# How specifications

This directory holds root-level technical designs, implementation constraints,
and verification requirements. The [root specification index](../README.md)
lists the active documents and decisions that govern them.

The approved conversation HTTP routing correction is implemented and verified
locally. The [correction report](../../../docs/task9-browser-routing-correction-2026-11-30.md)
records the exact rebuilt image and validated updated packet. The
[approved scope](task9-browser-api-routing-proposal-2026-11-30.md) leaves
changed-image activation, provider calls and publication separately gated.

For the current work sequence, use the
[2026-11-30 Task 9 acceptance resumption plan](task9-acceptance-resumption-2026-11-30.md).
It records restored inputs, completed cleanup/recipient/browser prerequisites and
the exact next bounded browser activation proposal without changing runtime scope.

The [current workspace state](workspace-state.md) and
[2026-11-20 documentation reconciliation](documentation-reconciliation-2026-11-20.md)
distinguish published artifacts, canonical runtimes and locally verified source
branches, and govern their derived current documentation.

Current designs include [message mentions and delivery](message-mentions-and-delivery.md),
[agent task dispatch](agent-task-dispatch.md),
[GitHub organization publication](github-organization-publication.md), and the
[ThoughtKhoral identity migration](thoughtkhoral-identity-migration.md).
The [Codex runtime design](codex-chat-agent.md),
[coordinated conversation plan](codex-room-conversations-implementation-plan.md)
and [maintenance/documentation audit](spec-driven-maintenance-audit-2026-11-19.md)
record the current conversation POC and published native-worker acceptance.
The MVP foundation and identity migration implementation plans remain as
historical execution records; later accepted decisions supersede their
outdated parser instructions where noted.
