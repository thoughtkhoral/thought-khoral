# ThoughtKhoral capability roadmap

This is a status view as of 2026-11-30, not a dated release commitment. The
[root specifications](../.ai/specs/README.md) and accepted decisions govern
scope; the [repository map](repository-map.md) identifies each component owner.

| Capability | Current state | Next gate |
| --- | --- | --- |
| Governed room MVP | Authenticated rooms, ordered event replay, mention-aware delivery, human `/decisions` workflow, and audited decision deletion are implemented. | Verify cross-component releases against the retained room contract. |
| Local agent tasks | In-process Action Items Agent and one deterministic A2A reference agent with two skills are implemented. | Keep task context, citations, credentials, and egress within the approved local boundary. |
| Codex room conversations | Experimental history-aware worker and room integration are implemented. Conversation v1.1, released consumers and compatibility sources `423d4e8`/`60ec83c` are published. Database maintenance and provider-isolated readiness passed. Prerequisites now pass: 54 offline guards, three composed cleanup scenarios, five Compose tests, exact images/recipient checks and two independent Safari fixture humans. Codex/mediator remain off. | The approved routing correction is implemented and verified locally: seven baked-image proxy tests and four interruption-cleanup cases pass. The approved startup stopped at a missing operator-inspection utility and safely restored the base. The approved fresh window reached admitted UI controls but exposed supervisor readiness/recovery defects; manual recovery restored the base. Complete the [provider-free supervisor hardening gate](../.ai/specs/how/task9-browser-supervisor-hardening-2026-11-30.md) and independent review before any further activation. The [prerequisite report](task9-prerequisites-2026-11-30.md) records actual scope. Task 9, registry-image and production acceptance remain open. |
| Pi agent and self-hosted model testing | Standalone spike scoped as a second agent harness with a separate acceptance record. | Run the [Pi spike](../.ai/specs/how/pi-self-hosted-model-spike.md) after the Codex browser window without model turns verifies startup and recovery. Schedule shared room integration after Codex Task 9 acceptance. |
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
2. **Run the standalone spike after Codex verifies browser readiness and
   recovery without model turns.** Use a deterministic mock endpoint first to
   verify request routing, response handling, cancellation and timeout cleanup.
   Then run the same basic text exchange against one self-hosted model with tools
   disabled and access restricted to the selected endpoint. Record mock and real
   inference results separately. The spike can run alongside Codex live acceptance.
3. **Integrate Pi into rooms after Codex Task 9 acceptance.** Test explicit room
   addressing, authorized context, session isolation and one rendered reply per
   turn. Use the two workers to identify which parts of the room conversation
   boundary can be shared. Give Pi its own model, restart and recovery evidence.
   Record unavailable capabilities explicitly. [Codex acceptance procedure](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md)
