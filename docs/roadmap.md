# ThoughtKhoral capability roadmap

This status view reflects the December 1, 2026 UTC verification. The
[root specifications](../.ai/specs/README.md) and accepted decisions govern
scope; the [repository map](repository-map.md) identifies each component owner.

| Capability | Current state | Next gate |
| --- | --- | --- |
| Governed room MVP | Authenticated rooms, ordered event replay, mention-aware delivery, human `/decisions` workflow, and audited decision deletion are implemented. | Verify cross-component releases against the retained room contract. |
| Local agent tasks | In-process Action Items Agent and one deterministic A2A reference agent with two skills are implemented. | Keep task context, citations, credentials, and egress within the approved local boundary. |
| Codex room conversations | Conversation v1.1, released consumers and compatibility sources `423d4e8`/`60ec83c` are published. The provider-isolated v3 retry passed four browser checks with two fixture humans, zero Codex turns and verified base recovery. | Execute the live-turn matrix in a reviewed window. Aggregate Task 9, registry-image release and production acceptance remain open. [Browser execution record](task9-acceptance-resumption-2026-11-30.md#verified-provider-isolated-browser-retry--2026-12-01) |
| Pi agent and self-hosted model testing | The standalone spike passed one live EnMaaS turn. Two browser users passed the mock room test. The independent worker then passed its CI, the two-human HTTP mock and the platform proxy isolation checks. | Verify the packaged browser flow with Keycloak and live EnMaaS. [Implementation plan](../.ai/specs/how/pi-room-integration-plan.md) |
| Multi-human and multi-agent demo | The deterministic Action Items and Reference Agent paths are implemented. The Reference Agent is healthy on the local stack and its dispatcher is stopped. | Rehearse the deterministic pair after restoring the base dispatcher. For a live model demo, pair Pi with Action Items after Task 4. Pi and Codex together need a combined profile and joint rehearsal. [Demo walkthrough](usage-examples.md#multi-human-demo-paths) |
| Room-scoped memory | Incubating in-memory graph/provenance and private mediated-ingestion proof are implemented; Codex does not use this proof. | Keep durable storage, Cognee, and any facilitator activation separately designed and approved. |
| External agents and MCP | Remote admission and MCP transport are deferred. | Approve admission, isolation, trust, and contract specifications before implementation. |
| Platform | Local rootless Compose and Kubernetes manifest validation are implemented; Codex packaging is opt-in. | Complete the Codex packaged-stack gate; define other production workload identity, networking, storage, and deployment requirements separately. |

The former `Decision:` chat-prefix facilitator is retired. A memory-derived
draft implementation may later occupy the gateway-owned facilitator port;
human approval remains the only way to activate normative room context.
Specification- and memory-guided Codex working directories are also a separate
future milestone, not current runtime behavior.

## Pi and self-hosted models

1. **Start from the scoped design.** Use the Pi SDK in a dedicated process and
   the existing `enmaas` configuration for
   `rits/meta-models/Muse-Spark-Open-816B-A42B-NVFP4`. Keep Ollama as a separate
   loopback test. The design records the SDK/RPC tradeoff, isolation requirements
   and acceptance cases.
   [Pi spike scope](../.ai/specs/how/pi-self-hosted-model-spike.md)
2. **Standalone spike complete.** The dedicated worker passed loopback checks for
   routing, response handling, cancellation, timeout and session isolation. It
   then returned one finalized reply from the configured EnMaaS model with tools
   disabled. [Mock and live results](pi-enmaas-spike-2026-12-01.md)
3. **Shared-room mock acceptance complete.** Two browser sessions verified
   explicit addressing, authorized context, one shared reply per turn, and
   transcript replay after reconnect. Worker tests covered receipt recovery
   after abrupt loss. [Pi shared-room design](../.ai/specs/how/pi-room-integration.md)
4. **Verify the packaged EnMaaS path.** Use Keycloak fixture identities and the
   reviewed opt-in Compose profile to exercise the same browser flow.
   [Live fixture plan](../.ai/specs/how/pi-room-integration-plan.md#task-4--live-fixture-acceptance)
