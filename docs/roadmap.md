# ThoughtKhoral capability roadmap

This status view includes the December 8, 2026 room v2 rehearsal and earlier capability checkpoints. The
[root specifications](../.ai/specs/README.md) and accepted decisions govern
scope; the [repository map](repository-map.md) identifies each component owner.
For the conference-room ambition and idea contribution path, see
[concept and engagement](concept-and-engagement.md). For who may perform which
room tasks and what is available now versus later, see the
[human and agent capability checklist](human-agent-capabilities.md).

| Capability | Current state | Next gate |
| --- | --- | --- |
| Conference-room collaboration (many humans × many agents) | Small-room reference demos with two humans and admitted reference agents prove pieces of the pattern. | Keep expanding verified multi-participant demos; do not treat current fixtures as the full ambition. [Concept](concept-and-engagement.md) |
| Goals with related decisions | Direction only: goals advanced by many decisions; shared decisions; goal dependencies. Today's `/decisions` workflow is the MVP stand-in. | Approve goal-model specifications before implementation. |
| Governed room MVP | Authenticated rooms, ordered event replay, mention-aware delivery, human `/decisions` workflow, and audited decision deletion are implemented. | Verify cross-component releases against the retained room contract. |
| Local agent tasks | In-process Action Items Agent and one deterministic A2A reference agent with two skills are implemented. | Keep task context, citations, credentials, and egress within the approved local boundary. |
| Codex room conversations | Conversation v1.1, released consumers and compatibility sources `423d4e8`/`60ec83c` are published. The provider-isolated v3 retry passed four browser checks with two fixture humans, zero Codex turns and verified base recovery. | Execute the live-turn matrix in a reviewed window. Aggregate Task 9, registry-image release and production acceptance remain open. [Browser execution record](task9-acceptance-resumption-2026-11-30.md#verified-provider-isolated-browser-retry--2026-12-01) |
| Pi agent and self-hosted model testing | Two Keycloak users completed two live turns against a self-hosted model in a disposable packaged workspace and replayed both shared replies. | Rehearse Pi together with Action Items. [Implementation plan](../.ai/specs/how/pi-room-integration-plan.md) |
| Controlled room v2 | Two users verified direct citation, one-hop delegation, denial of a targeted source, and ordered replay in the isolated Compose profile. | Review the component branches in dependency order. [Rehearsal record](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/docs/room-v2-rehearsal-2026-12-08.md) |
| Multi-human and multi-agent demo | Pi passed the two-human live browser fixture. The Action Items and Reference Agent paths are implemented. | Rehearse Pi and Action Items together. The deterministic pair needs the base dispatcher restored. Pi and Codex together need a combined profile and joint rehearsal. [Demo walkthrough](usage-examples.md#multi-human-demo-paths) |
| Room-scoped memory | Incubating in-memory graph/provenance and private mediated-ingestion proof are implemented; Codex does not use this proof. | Keep durable storage, Cognee, and any facilitator activation separately designed and approved. |
| Domain experts, general thinkers, and standards-based skills | Direction: domain and general-thinker agents plus portable skill execution (for example [Agent Skills](https://agentskills.io/home)) using room context as input. Reference integrations exist for demos. | Approve admission and skill-contract specifications; keep reference demos distinct from open ecosystem admission. |
| External agents and MCP | Remote admission and MCP transport are deferred. | Approve admission, isolation, trust, and contract specifications before implementation. |
| Platform | Local rootless Compose and Kubernetes manifest validation are implemented; Codex packaging is opt-in. | Complete the Codex packaged-stack gate; define other production workload identity, networking, storage, and deployment requirements separately. |

The former `Decision:` chat-prefix facilitator is retired. A memory-derived
draft implementation may later occupy the gateway-owned facilitator port;
human approval remains the only way to activate normative room context.
Specification- and memory-guided Codex working directories are also a separate
future milestone, not current runtime behavior.

## Pi and self-hosted models

1. **Start from the scoped design.** Use the Pi SDK in a dedicated process and
   an operator-provided self-hosted model endpoint. Keep Ollama as a separate
   loopback test. The design records the SDK/RPC tradeoff, isolation requirements
   and acceptance cases.
   [Pi spike scope](../.ai/specs/how/pi-self-hosted-model-spike.md)
2. **Standalone spike complete.** The dedicated worker passed loopback checks for
   routing, response handling, cancellation, timeout and session isolation. It
   then returned one finalized reply from the configured self-hosted model with tools
   disabled. [Mock and live results](pi-self-hosted-model-spike-2026-12-01.md)
3. **Shared-room mock acceptance complete.** Two browser sessions verified
   explicit addressing, authorized context, one shared reply per turn, and
   transcript replay after reconnect. Worker tests covered receipt recovery
   after abrupt loss. [Pi shared-room design](../.ai/specs/how/pi-room-integration.md)
4. **Packaged self-hosted model acceptance complete.** Two Keycloak fixture users
   verified shared replies, continuation and replay after reload.
   [Live fixture plan](../.ai/specs/how/pi-room-integration-plan.md#task-4--live-fixture-acceptance)
