# How specifications

**Codex Task 9.** The provider-isolated v3 browser retry passed four checks
with two fixture humans and verified base recovery. The live-turn matrix,
registry-image release and production acceptance remain open.
[Browser execution record](../../../docs/task9-acceptance-resumption-2026-11-30.md#verified-provider-isolated-browser-retry--2026-12-01)

**Pi.** The standalone SDK worker passed one live EnMaaS turn. The shared-room
composer, broker, mediator and SDK worker passed the two-human browser fixture
with synthetic identities and a loopback mock. Full Compose browser acceptance
with Keycloak and live EnMaaS remains Task 4. [Pi implementation plan](pi-room-integration-plan.md)

[Current workspace source and evidence map](workspace-state.md)

The following dated notes record earlier attempts.

The November 30 readiness check verified both fixture humans' browser access.
The prepared packet retained the reviewed images and used a verified kernel
route inspector and a fresh internal-only provider network.
[Earlier readiness review](../../../docs/task9-browser-retry-readiness-2026-11-30.md)

Earlier activation attempt — 2026-11-30: startup stopped at actual route
inspection because the operator used `ip`, absent from the frozen image. The
supervisor restored seven healthy base services with original images and
protected state unchanged. Proxy/worker/mediator and corrected UI were not
started; no provider call or turn occurred. A replacement read-only kernel
inspector passed checks in the exact image. The earlier stalled browser
prerequisite was resolved in the later retry.
[Earlier execution report](../../../docs/task9-browser-activation-2026-11-30.md)

This directory holds root-level technical designs, implementation constraints,
and verification requirements. The [root specification index](../README.md)
lists the active documents and decisions that govern them.

The approved conversation HTTP routing correction is implemented and verified
locally. The [correction report](../../../docs/task9-browser-routing-correction-2026-11-30.md)
records the exact rebuilt image and validated updated packet. The
[approved scope](task9-browser-api-routing-proposal-2026-11-30.md) leaves
changed-image activation, provider calls and publication separately gated.

The Codex acceptance plan records restored inputs, the successful no-turn
browser retry and the remaining live matrix. The Pi plan tracks its own
packaged browser and live EnMaaS gate.
[Codex acceptance plan](task9-acceptance-resumption-2026-11-30.md) · [Pi implementation plan](pi-room-integration-plan.md)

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
