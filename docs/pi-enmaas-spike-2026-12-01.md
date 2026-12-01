# Pi and EnMaaS feasibility result

The standalone Pi SDK spike passed on December 1, 2026 UTC, after Task 9's
provider-isolated browser retry completed and the base stack recovered.
It used the installed Pi SDK 1.6.1 and Node.js 25.5.0.

## Loopback mock

| Check | Result |
| --- | --- |
| Streaming text | One Chat Completions request without tool definitions produced one finalized reply. |
| Fresh session isolation | The second worker request excluded the first session's canary. |
| Model and destination validation | An unconfigured model and an unapproved destination each produced zero requests. |
| Provider error | A scripted HTTP 400 produced an explicit failure without a completed reply. |
| Tool call in provider response | The worker rejected the response before Pi dispatched an executable tool. |
| Cancellation and deadline | Both interrupted a partial stream, closed the connection and let the child exit without returning a completed reply. |

## Live EnMaaS

Pi sent one synthetic text request through `enmaas` using its saved provider
credential. EnMaaS returned HTTP 200 and reported
`rits/meta-models/Muse-Spark-Open-816B-A42B-NVFP4`, matching the requested model.
Pi finalized one reply containing the exact requested marker, `PI_ENMAAS_OK`,
and exited normally. The parent removed the disposable session directories.

The disposable prototype used an in-memory session and disabled tools,
extensions, skills, and context discovery. Its request guard allowed one HTTPS POST to the configured
Chat Completions endpoint, blocked redirects, and forwarded only the fixed
instructions and synthetic prompt. The guard enforced the destination at the
application layer. OS-level network isolation, shared-room admission, rendering,
and restart recovery remain unverified. The Codex live acceptance matrix and
the Ollama loopback case remain open.

[Pi spike scope](../.ai/specs/how/pi-self-hosted-model-spike.md) · [Pi SDK configuration](https://docs.pi.dev/latest/sdk#configuring-a-session)
