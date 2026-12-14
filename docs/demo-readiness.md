# ThoughtKhoral demo readiness

Derived from the [workspace demo readiness](../.ai/specs/how/workspace-state.md#demo-readiness)
checkpoint and
[open-source documentation criteria 12–14](../.ai/specs/what/open-source-documentation.md#acceptance-criteria).
Rehearsal checkpoint for December 11, 2026.

These demos are **reference** proofs of the shared-room pattern. For the
conference-room ambition and how to contribute ideas without running the stack,
see [concept and engagement](concept-and-engagement.md).

## If the stack is down

Follow the platform
[Start and verify](https://github.com/thoughtkhoral/thought-khoral-platform/blob/main/README.md#start-and-verify)
path from a `thought-khoral-platform` checkout with the sibling component
repositories present.

1. Create the external PostgreSQL volume when it is absent, using the
   platform Start and verify commands (honoring `THOUGHT_KHORAL_POSTGRES_VOLUME`
   when set).
2. From the platform directory: `podman-compose up --build -d`, then
   `bash scripts/smoke.sh`.
3. Open [localhost:8082](http://localhost:8082). Sign in with the documented
   development accounts (`alice` / `alice-dev-only`, `bob` / `bob-dev-only`).
4. Use two cookie-isolated browser sessions (separate browser profiles, or one
   normal window and one private window). Two tabs in the same profile share
   the Keycloak session.
5. Mint a fresh room UUID for the demo. The sample room in the platform README
   may already contain history on the preserved volume.
6. Select mention targets from the `@` roster. Do not free-type unknown tokens.
7. When finished, `podman-compose down` stops the stack and preserves the
   volume.

Base profile file: `compose.yaml`. A sibling-main rebuild is not the same as
the December 11 rehearsed image pins below.

## Run the two-human room demo

Use the local workspace at [localhost:8082](http://localhost:8082). Open two
cookie-isolated browser sessions, sign in as Alice and Bob, and enter the same
fresh room UUID in both sessions. Use synthetic room content. The live room and
task examples are in the [usage guide](usage-examples.md).

1. Alice posts a room-wide update. Bob sees it without reloading.
2. Alice selects herself from the `@` roster and chooses **Mentioned
   participants only**. Alice sees the note in her transcript and Bob sees only
   the public update.
3. In Bob's composer, select **Everyone in room** and post the formatted
   item below. Both browsers see the same completed Action Items result.
   Reload Bob's browser and enter the room again if prompted. The public
   update and result reappear with the targeted note still absent.
4. Alice enters `/decisions`, creates a draft, and confirms it. Bob opens
   **Collective memory** and sees the confirmed decision.

```text
@action-items
- Prepare pilot release notes | owner: Bob | due: Friday
```

The December 11 rehearsal exercised all four steps in independent Chromium
sessions. Bob's reloaded transcript showed the public update and completed
task. His collective memory stayed empty until Alice confirmed the draft.

The rehearsed base UI was built from `29a9400` and the broker from `673294e`.
Close the **Participants** panel before sending on that image. In the
December 11 Chromium rehearsal the open panel intercepted the Send button.
Layout demos that need the composer with the participant drawer open use UI
`9c36a33` (or a later image that includes that fix), not the December 11 base
pin alone. [Room v2 and layout evidence](../.ai/specs/how/workspace-state.md#demo-readiness)

## Additional demos and their limits

| Scenario | Profile | Classification | What the evidence supports | What the presenter needs |
| --- | --- | --- | --- | --- |
| **Room v2 briefs and delegation** | Opt-in multi-agent Compose profile on `15432`, `18080`, `18081`, `18082` | Live click-path after fixture handover | Two humans published a brief, retrieved a cited summary, and saw one attributed Reference Agent child after delegation and reload. The recorded fixture also checked targeted privacy and duplicate invocation. | Stop any Task 9 or other Compose project that still binds `18080`–`18082`. Use the pinned [room v2 rehearsal](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/README.md#room-v2-rehearsal) procedure and the December 8 [image identities](https://github.com/thoughtkhoral/thought-khoral-platform/blob/595fd84201a0a17b3097884db346a4406386a516/docs/room-v2-rehearsal-2026-12-08.md#source-and-image-identities). [Room v2 walkthrough](usage-examples.md#room-v2-briefs-and-delegation) |
| **Base Reference Agent** | Base `compose.yaml` with `thought-khoral-agent-gateway` running | Live click-path after restoring the dispatcher | The deterministic Reference Agent implements cited summaries and formatted action items. | On the December 11 inventory the Reference Agent was healthy and the shared dispatcher was stopped. Start `thought-khoral-agent-gateway` before `summarize-context`. Do not run the egress fail-stop recreate when egress and the Reference Agent are already healthy. The in-process Action Items Agent does not need that dispatcher. [Reference Agent walkthrough](usage-examples.md#example-4-request-a-cited-summary-from-the-local-reference-agent) |
| **Pi** | `compose.pi.yaml` plus reviewed private packet | Narrate-from-evidence, or live only with private inputs | The December 1 packaged fixture ran two live browser turns against a self-hosted model. Both people saw each reply once, including after reload. | Pi is inactive on the running base stack. Follow the platform [Pi operator guide](https://github.com/thoughtkhoral/thought-khoral-platform/blob/main/docs/pi-local.md). Live model pins and secrets are outside Git. The combined Pi and Action Items sequence still needs a rehearsal. [Pi acceptance record](../.ai/specs/how/pi-room-integration-plan.md#accepted-live-fixture-on-december-1-2026) |
| **Codex** | Codex packaged profile plus reviewed live packet | Narrate-from-evidence for ordinary demos | The December 11 supervised fixture demonstrated same-thread continuation after restart, model switching on the same thread, and a fresh thread with defaults restored. The newly merged broker and worker images subsequently passed provider-free package checks. | Codex is inactive on the running base stack. Narrate the [live record](codex-conversation-status.md#task-9-live-model-switch--2026-12-11). Do not treat Task 4 acceptance as a click-path: its fixture humans are Maya and Leo, and hardened images still need a fresh reviewed packet. [Live procedure (gated)](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md#task-4-separately-reviewed-live-window-and-acceptance) |
| **Pi and Codex together** | Combined profile not yet verified | Open rehearsal | Each agent has isolated fixture evidence. | Simultaneous availability and alternating live turns in one room still need a combined profile and rehearsal. |

The **Collective memory** drawer shows human-confirmed room decisions. The
separate memory-engine proof implements private ingestion and in-memory
provenance. Durable memory, Cognee integration, memory-derived decisions,
and live model retrieval from memory are outside the demo. [Memory proof](usage-examples.md#developer-example-inspect-the-memory-proof)

Codex denial without fallback was tested with a synthetic provider response.
Live provider denial, live tool and egress probes, registry image release,
aggregate Task 9 acceptance, and production acceptance remain open.
[Provider-denial check](codex-conversation-status.md#task-9-packaged-provider-denial-check--2026-12-11)
