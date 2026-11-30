# Pi agent and self-hosted model spike

## Status and timing

The roadmap scopes Pi as a second agent harness for ThoughtKhoral. This is the
standalone feasibility work. Start the spike after Task 3 verifies Codex browser
readiness and base recovery without model turns. It can run alongside Codex
live acceptance. Schedule shared room integration after Codex Task 9 acceptance.
[Roadmap](../../../docs/roadmap.md#pi-and-self-hosted-models) · [Current Codex procedure](task9-acceptance-resumption-2026-11-30.md)

The immediate Codex work is to assemble and preflight the exact v3 browser
packet and execute the reviewed window. The supervisor and delayed-start guard
passed offline verification. [Supervisor verification](../../../docs/task9-browser-supervisor-offline-2026-11-30.md)

## Question and proposed boundary

Can a dedicated Pi worker run an explicit text turn against one self-hosted model,
return one complete reply, and stop cleanly on cancellation or timeout while
keeping tools, local resources, and network destinations under operator control?

| Option | Fit for the spike |
| --- | --- |
| Pi SDK inside a dedicated Node.js worker process | Preferred. The worker can explicitly supply model, session, settings, resource loader, and tool configuration while its parent owns the deadline and process cleanup. [Pi SDK](https://docs.pi.dev/latest/sdk#configuring-a-session) |
| Pi CLI in RPC mode | Useful when the parent is written in another language and needs Pi's native subprocess protocol. The RPC command set includes direct shell execution, so a future adapter would need a closed command allowlist in addition to configuring model-facing tools. [Pi RPC](https://docs.pi.dev/latest/rpc) · [RPC commands](https://docs.pi.dev/latest/rpc-commands#bash) |
| Direct provider client | Useful for diagnosing the model endpoint independently. It leaves the Pi session and turn lifecycle untested. |

The proposed SDK spike uses one fresh in-memory session per run, fixed
instructions and synthetic prompts. The worker supplies empty tools and an
explicit resource loader without project or user discovery, skills, or MCP.
Load only the reviewed provider extension if the connection requires one.
Its parent passes an allowlisted text request and receives a bounded result.
The operator supplies the model connection and any scoped credential through
private configuration. Verify actual requests and process state as well as the
SDK configuration. Pi's default SDK setup includes file-backed settings and
resource discovery. [Pi SDK configuration](https://docs.pi.dev/latest/sdk#configuring-a-session)

## First test target

Use the `enmaas` provider and model
`rits/meta-models/Muse-Spark-Open-816B-A42B-NVFP4` for the first real test. The
operator confirmed that this connection is already configured and usable from
the local Pi installation. A read-only check of the provider and model metadata
confirmed `openai-completions` transport and an explicit base URL. At spike
execution, confirm its authentication mechanism and bind only the required
provider configuration and credential to the dedicated worker. Review any required provider extension
as an explicit dependency. Restrict worker egress to the intended provider
destinations and use a synthetic prompt. Local Pi access is a prerequisite
observation. The dedicated worker's connectivity and inference still need proof.

Use a scripted OpenAI Chat Completions mock before the real run. Keep the
model adapter and text projection the same in both modes
so failures can be attributed to the mock, the endpoint, or the harness. Confirm
the pinned SDK release and Node runtime before implementing the fixture.

Retain Ollama with `qwen2.5:1.5b` as a separate loopback test for a model served
on the development host. Ollama is installed, and a read-only check on
2026-11-30 found no listener on port 11434. Record a separate result if this
target is tested. [Ollama OpenAI compatibility](https://docs.ollama.com/api/openai-compatibility)

## Verification sequence

| Case | Evidence required |
| --- | --- |
| Mock success | The scripted server sees one request matching the configured provider transport and model, with no tool definitions. Streamed chunks yield exactly one finalized reply. |
| Unsupported settings and provider errors | Invalid model selection and unauthorized destinations are rejected before a request. A provider error or a returned tool call produces an explicit failure without execution or fallback. |
| Cancellation and timeout | A stalled or incomplete stream is canceled. The parent verifies request closure and process exit within the configured deadline and shutdown grace. Partial text is never reported as a completed reply. |
| Session isolation | A second fresh run's captured request excludes a unique canary from the first run. Keep scoped authentication in private configuration and omit credentials and personal session data from evidence. |
| Real inference through `enmaas` | The same worker completes one synthetic text exchange with the exact configured model. Record the provider, requested model and any reported model identifier, outcome, and cleanup. Keep real inference evidence distinct from mock results. |

Classify each case as passed, failed, or unavailable. If the isolated worker
cannot use the configured provider, record the specific blocker. Use the result
to decide whether to pursue the worker and where to integrate it. Shared room admission,
authorized history, durable sessions, restart receipts, and rendering are
acceptance work for the later Pi integration. The platform owns room admission
and the worker owns runtime execution, consistent with the existing ownership
model. [Decision 009](../decisions/009-codex-chat-agent.md)
