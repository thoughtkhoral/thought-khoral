# Pi feasibility with a self-hosted model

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

## Live test with a self-hosted model

Pi sent one synthetic text request to a self-hosted model using the operator's
private endpoint. The endpoint returned HTTP 200 and reported
the requested model. Pi finalized one reply containing the expected marker and
exited normally. The parent removed the disposable session directories.
External contributors can reproduce the loopback mock using the public fixture.

The disposable prototype used an in-memory session and disabled tools,
extensions, skills, and context discovery. Its request guard allowed one HTTPS POST to the configured
Chat Completions endpoint, blocked redirects, and forwarded only the fixed
instructions and synthetic prompt. The guard enforced the destination at the
application layer. The later shared-room acceptance separately verified the
packaged browser path and includes the runtime isolation evidence. The Ollama
loopback case remains open.

[Pi spike scope](../.ai/specs/how/pi-self-hosted-model-spike.md) · [Shared-room acceptance](../.ai/specs/how/pi-room-integration-plan.md#accepted-live-fixture-on-december-1-2026) · [Pi SDK configuration](https://docs.pi.dev/latest/sdk#configuring-a-session)
