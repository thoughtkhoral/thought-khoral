# ThoughtKhoral capability roadmap

This is a status view as of 2026-11-30, not a dated release commitment. The
[root specifications](../.ai/specs/README.md) and accepted decisions govern
scope; the [repository map](repository-map.md) identifies each component owner.

| Capability | Current state | Next gate |
| --- | --- | --- |
| Governed room MVP | Authenticated rooms, ordered event replay, mention-aware delivery, human `/decisions` workflow, and audited decision deletion are implemented. | Verify cross-component releases against the retained room contract. |
| Local agent tasks | In-process Action Items Agent and one deterministic A2A reference agent with two skills are implemented. | Keep task context, citations, credentials, and egress within the approved local boundary. |
| Codex room conversations | Experimental history-aware worker and room integration are implemented. Conversation v1.1, released consumers and compatibility sources `423d4e8`/`60ec83c` are published. Database maintenance and provider-isolated readiness passed. Prerequisites now pass: 54 offline guards, three composed cleanup scenarios, five Compose tests, exact images/recipient checks and two independent Safari fixture humans. Codex/mediator remain off. | The approved routing correction is implemented and verified locally: seven baked-image proxy tests and four interruption-cleanup cases pass. The approved startup stopped at a missing operator-inspection utility and safely restored the base. The approved fresh window reached admitted UI controls but exposed supervisor readiness/recovery defects; manual recovery restored the base. Complete the [provider-free supervisor hardening gate](../.ai/specs/how/task9-browser-supervisor-hardening-2026-11-30.md) and independent review before any further activation. The [prerequisite report](task9-prerequisites-2026-11-30.md) records actual scope. Task 9, registry-image and production acceptance remain open. |
| Room-scoped memory | Incubating in-memory graph/provenance and private mediated-ingestion proof are implemented; Codex does not use this proof. | Keep durable storage, Cognee, and any facilitator activation separately designed and approved. |
| External agents and MCP | Remote admission and MCP transport are deferred. | Approve admission, isolation, trust, and contract specifications before implementation. |
| Platform | Local rootless Compose and Kubernetes manifest validation are implemented; Codex packaging is opt-in. | Complete the Codex packaged-stack gate; define other production workload identity, networking, storage, and deployment requirements separately. |

The former `Decision:` chat-prefix facilitator is retired. A memory-derived
draft implementation may later occupy the gateway-owned facilitator port;
human approval remains the only way to activate normative room context.
Specification- and memory-guided Codex working directories are also a separate
future milestone, not current runtime behavior.
