# Pi shared-room integration implementation plan

> **For agentic workers:** Use Superpowers executing-plans and carry out the
> work inline. Treat each checkbox as a separately verifiable step.

**Goal:** Let two humans explicitly address an admitted Pi participant in a
fixture room and see exactly one shared text reply per accepted turn.

**Architecture:** The broker freezes the authorized room-wide transcript and
owns the task and reply. The mediator calls an independently deployed Pi
worker, which starts a fresh SDK session for each turn.

**Tech stack:** JSON Schema 2020-12, Rust, PostgreSQL, Node.js, the pinned Pi SDK,
rootless Podman, and the existing browser client.

**Spec:** [Pi shared-room integration](pi-room-integration.md).

**Current implementation:** Tasks 1–3 passed on the initial candidate
branches. After repository extraction, Task 4 passed on the local packaged
profile with the standalone Pi worker and two Keycloak identities. Both browsers
verified two live turns against a self-hosted model and replayed the replies.
[Workspace source map](workspace-state.md)

## Task 1 — Contract and broker persistence

Files are owned by the contracts worktree `pi-room-contract` and the broker
worktree `pi-room-broker`.

- [x] Add the room text turn v1 schema with explicit submission, stable
  reservation, frozen context and terminal text or failure shapes. Run
  `node --test test/room-text-turn.test.mjs` and `npm test`.
- [x] Add migration 0008 and `src/room_text_turn.rs`. Reuse the room transaction,
  request ledger, bounded public transcript projection and ordinary room
  event format. Use an explicit fixture room and authenticated human allowlist
  while the gateway has no general room membership store.
- [x] Run `cargo test --offline --test room_text_turn_test` against a disposable,
  migrated PostgreSQL database. Include the retained conversation context,
  protocol, store and service suites. Verify byte equality between the contract
  schema and the initial broker copy before publishing either artifact.

The local contracts commit is `a6c7d00` and the broker commit is `df254a4`.
The contracts suite passed, including four new Pi schema cases. The two Pi
PostgreSQL tests and all 56 retained conversation tests passed. The Pi tests
cover concurrent reservation and completion retries, second-human continuation,
private and cross-room message and decision exclusion, and expired authority.
The broker schema matched the committed contract bytes. This checkpoint
exercises the broker store directly. The HTTP and workload entry points are
part of Task 2.

## Task 2 — Authenticated broker routes and mediation

- [x] Expose submit and task view for humans, then claim, authority and terminal
  result for the Pi mediator. Bind internal routes to a separate workload
  audience and configured client. Route authorization and dispatch must recheck
  the configured fixture admission and the task deadline. Service tests must
  reject ordinary WebSocket chat as a trigger, targeted submit, unauthorized
  users, and any mediator with the wrong credential or task binding.
- [x] Connect the mediator to the pinned Pi worker protocol. Use one task ID and context
  digest per invocation. When delivery is uncertain, read the durable worker
  receipt before taking any terminal action. Verify normalized failure and
  identical completion retries in a deterministic HTTP fixture.

Broker routes are in local commit `c8e0519`. The standalone mediator is in
`e9d323b`. The broker passed 59 tests against disposable PostgreSQL and the
mediator worktree passed 59 tests using loopback HTTP fixtures. The separate
12-test Codex dispatcher suite could not bind port 8080 because the running
base gateway owns it.

The fixture-room admission setting is `THOUGHT_KHORAL_PI_ROOM_ADMISSION_JSON`
with `roomId` and `humanIds`. The browser routes use `/api/room-text-turns/v1`.
The mediator's internal routes use `/internal/room-text-turns/v1` and require
the `thought-khoral-pi-mediator` Keycloak client and
`thought-khoral-pi-room-broker` audience. The mediator uses a separate
worker credential and an owner-only state directory.

The worker listens on the pinned internal service
`thought-khoral-pi-agent:9093`. `POST /v1/turns` accepts the frozen input and
returns 202 while running or 200 with a terminal result.
`GET /v1/receipts/{task}` returns 404 for an unknown task, 202 for an
in-flight task, or 200 with the bound terminal result. Both require the
worker bearer credential. The mediator persists dispatch intent before POST
and polls receipts after uncertain delivery. A terminal result is stored
before broker submission so a lost acknowledgement can be retried.

This checkpoint verified the broker and mediator separately. Task 3 exercised
the broker, mediator and real SDK worker together with a mock provider.

## Task 3 — Worker, platform, and browser

- [x] Package the Pi worker with fixed SDK and model, explicit resources, empty
  tools and no session persistence. Give it a durable receipt ledger keyed by
  task and bound context. Run mock cases for successful streaming, interrupted
  and expired work, restart, and lost completion acknowledgement.
- [x] Package the worker and a dedicated provider proxy in an opt-in profile.
  Verify running IPv4 and IPv6 routes, isolation from direct provider calls,
  recipient-specific credential mounts, and shutdown with the proxy absent.
- [x] Expose Pi in the admitted composer and use broker events for replies. Test
  two humans, public delivery, draft retention, continuation, reload, and one
  rendered reply per task. Test private and cross-room exclusion with canaries.

The worker package and smoke runner are in local platform commit `1b07ad2`.
The mediator fixture driver is in `4b9b27b`. The ARM64 image
`localhost/thought-khoral-pi-agent:room-mock` has image ID
`sha256:102532fa6dd4eaaa49aee3479cc5bf80734c68f192e27b4aad4e899103ce6a4c`.
Startup, shutdown, and all four worker tests passed in the non-root image with
external networking disabled. The tests cover durable replay, provider failure,
tool rejection, timeout, and receipt recovery after abrupt worker loss.

The HTTP smoke used the actual broker and PostgreSQL, the mediator
dispatcher with a signed fixture workload token, and the real Pi SDK worker
with a loopback mock provider. Alice and Bob each submitted an explicit turn
and could read the other's completed task. A duplicate submission reused the
same reservation. Exactly two provider requests produced two persisted Pi
replies. The second request included the first Pi reply, and both excluded
private and cross-room canaries. The fixture authenticates with synthetic
RS256 tokens.

The opt-in overlay and provider proxy are in platform commit `241d509`.
The merged Compose render passed. A disposable Podman run verified the IPv4
and IPv6 kernel filter, blocked direct worker connections to reachable TLS
fixtures in both families, and completed Pi inference through the production
proxy against a mock TLS endpoint. The recipient-specific Pi secret mounts
had the expected owners and read-only permissions. Stopping the proxy stopped
the shared namespace and worker. A separate disposable Keycloak realm issued
the dedicated Pi audience with a four-minute workload token lifespan.

The local worker, proxy, mediator, Pi broker, and fresh-database image builds
passed. The platform's operator guide is now `docs/pi-local.md`. The proxy
proof used a mock provider.

In Safari, Alice selected **Pi Agent** and submitted a public turn. Bob used
`@pi-agent` for a follow-up. Both saw the two broker-published replies, and
Alice saw both again after reconnecting. The composer held a draft sent with
private delivery. The mock recorded two SDK requests and PostgreSQL held two
replies. The second request included the first reply. Both requests excluded
the targeted and cross-room canaries. The browser fixture served the workspace
through Vite and used synthetic RS256 tokens.

The UI commit is `ef7b1b1`, the broker admission commit is `bbcd411`, the
platform overlay and browser fixture are in `783a5a3`, and the mediator fixture
timeout is in `b7e1377`. The UI suite passed 197 tests with one skip. All 60
broker tests and nine mediator unit tests passed. The mediator suite's ignored
platform fixture ran through both the HTTP and browser smoke commands. The UI
and broker image builds passed. The base and opt-in Compose renders verified
the reviewed image selection and marker mount. The baked Nginx image served
the opt-in marker and preserved the path, synthetic authorization and origin
headers on Pi admission GET and turn POST requests to a disposable upstream.

| Local candidate image | Image ID |
| --- | --- |
| `localhost/thought-khoral-workspace-ui:pi-room-browser` | `sha256:d734f9e15c730746050a05ba9431d16ffbd3c0bc18b10e4898ad28ed87c955a5` |
| `localhost/thought-khoral-room-gateway:pi-room-browser` | `sha256:bd71ed221f2fba37871f84472893062835c1cd5a4b5ef8609aa396350868c504` |

Task 4 records full Compose browser acceptance with Keycloak identities and
a live self-hosted model.

### Repository extraction before Task 4

- [x] Create the independent `thought-khoral-pi-agent` repository from the
  verified worker package and Containerfile. Preserve the SDK, protocol and
  contract schema bytes. Run the standalone worker suite and build its image.
- [x] Replace the platform build context with a required reviewed image input.
  Make both the Compose render and disposable runtime smoke exercise this
  boundary. Run the integrated HTTP fixture against the independent checkout.
- [x] Add Pi to the repository catalog and specification hierarchy. Record
  exact source and image identities, and distinguish earlier fixture evidence
  from verification of the extracted package.

The standalone worker revision is `ccd86b9` and the updated platform profile
is `16a5f80`. The ARM64 worker image is
`sha256:bc2e65101c1041dac626af5c281c33591a87c2013a3f60253e3cec64ab609ad6`.
The four standalone worker tests, Compose image selection, two-human HTTP
mock and disposable IPv4/IPv6 proxy isolation and shutdown all passed. The
copied worker code, tests, package lock and schema match the original bytes.
Task 4 combined the reviewed standalone image, Keycloak fixture identities
and a self-hosted model in the packaged browser path.

## Task 4 — Live fixture acceptance

- [x] Assemble the runtime packet with the exact fixture room, pinned images,
  isolated Compose resources, and the pinned self-hosted model endpoint.
- [x] Rehearse Compose startup with the provider network internal and a synthetic
  provider credential. Verify the packaged workspace route, disposable Keycloak
  PKCE for both humans, Pi admission, the dedicated workload audience, and an
  empty room-turn ledger.
- [x] Review the concrete live packet and run its two synthetic browser turns.
  Record the model identity, the shared persisted replies and reload. Run the
  retained Codex and Reference Agent regression checks, then verify cleanup
  and base health.

The December 1 preparation pins twelve local ARM64 images in the owner-only
runtime packet at `/private/tmp/tk-pi-demo-52f849ee-s2qloppi/review.json`. The
disposable stack owns its database, identities, volumes and networks. It
publishes only loopback browser and Keycloak ports. The packaged workspace uses
a fixture bootstrap with its Keycloak origin changed to the disposable port.
The rehearsal used synthetic credentials and allocated zero model turns.

The approved live attempt reached both Keycloak browser sessions. Alice's
scripted message reserved a turn. The mediator exited during startup because
its runtime image lacked a CA trust bundle. The turn was never claimed, and
Bob's scripted turn was held. The Pi namespace owner also exited with its
generic isolation failure. Base Keycloak stopped with an out-of-memory exit
and was restarted using the original container. The live acceptance remains
open. Cleanup removed the disposable resources and the original seven base
services were healthy after recovery.

The local platform change installs the Debian CA bundle in the mediator
runtime image. The old image reproduced the missing-bundle check. The rebuilt
ARM64 image at `sha256:4b5f386bb012fc4141fa7d95a74c6f6c36ae3f4ac07ee970bb026712a9837290`
passed the bundle check and stayed initialized until the network-disabled
startup probe timed out. All 38 selected room UI tests and eight deterministic
Reference Agent tests passed. The next live packet needs the rebuilt mediator
image, a rehearsal with bounded memory use, and evidence that the Pi namespace
stays healthy for the full browser window.

The December 1 follow-up used eight disposable services with memory limits
totaling 1,040 MiB. Both fixture users passed Keycloak PKCE and Pi admission
after the cold-login timeout was raised from five to 25 seconds. All eight
containers, including the Pi namespace owner and rebuilt mediator, stayed
running through 25 samples over the full 360-second browser window. The
provider network stayed internal, and the room-turn ledger remained empty.
Cleanup removed the disposable stack and preserved all seven base container
identities. All seven base services were healthy after cleanup.

The updated live packet is at
`/private/tmp/tk-pi-demo-52f849ee-s2qloppi/lean-review.json`. It pins the
eight images, the bounded Compose configuration and the two scripted browser
turns for the live acceptance run against a self-hosted model.

The headless browser acceptance initially stopped before submitting a prompt.
The packaged UI requires explicit room entry, and the Keycloak callback
reloads the workspace and resets room selection. During parallel browser
sign-in the disposable Keycloak also exited with code 137. The fixture
watchdog stopped the run and preserved all seven base container identities.
The provider-blocked retry initiated the hosted PKCE flow once per session,
signed Alice and Bob in sequentially, and explicitly entered the room after
each callback and reload. Both Chrome sessions passed Pi admission and
re-entry, the turn ledger stayed empty, and fixture cleanup passed.

The sequential live retry admitted Alice and Bob in separate Chrome sessions.
Alice used the Pi selector. The mediator claimed her turn, and the broker
persisted exactly one reply from the pinned self-hosted model. The reply
summarized Alice's instruction as data and omitted `PI-ONE`. Both synthetic privacy
canaries were absent from the broker's frozen input. The browser acceptance
stopped at the first marker, before Bob's scripted submission. Live replay
and second-human continuation remain open. Cleanup removed the disposable
containers, volumes, secrets and networks. All seven base services retained
their original container identities and were healthy afterward.

The worker serializes the validated trigger with the rest of the transcript
under a single untrusted-data instruction. The next implementation step is
to give the broker-validated trigger a distinct place in the model request
while keeping prior transcript text and decisions as data. Verify the
role boundary, unchanged authorization projection, and disabled tools with
a deterministic provider fixture before repeating the live browser check.

The standalone Pi worker now sends a distinct `request` and `context` in the
existing JSON user message. The five worker tests passed, including rejection
of a mismatched trigger ID and inspection of the actual SDK request. The
two-human loopback room test persisted two replies, included Pi's first reply
in the second turn's context, and excluded both privacy canaries. The local
ARM64 image is `sha256:45f12f136d68bb3d86ffed6fa98863290c601c8cf3cc33eab9938e17d577b113`.
Both fixture users passed the packaged browser preflight with that image,
including room re-entry after reload. The provider network was blocked, the
turn ledger remained empty, and cleanup preserved all seven base services.
The review packet for the candidate is at
`/private/tmp/tk-pi-demo-52f849ee-trigger-context/lean-review.json`.

The approved live run with the rebuilt worker passed both browser sign-ins
and Pi admission. Alice submitted the first scripted prompt and the turn
reached `running`; the last ledger sample showed no reply and excluded both
privacy canaries. The Pi egress namespace owner then exited with code 1.
Podman reported `OOMKilled=false` for the owner and logged both the proxy and
worker exiting in the same second. The retained owner log reported generic
isolation failure. The browser run ended before Bob's submission, and the
outcome of the first provider request remains unverified. Cleanup removed the
fixture containers, volumes, secrets and networks. All seven base containers
retained their identities and were healthy.

An internal TLS diagnostic completed two delayed mock turns through the same
proxy and worker image pins at the live memory limits. The egress owner,
proxy and worker recorded zero cgroup OOM events. Stopping the mock fixture's
proxy stopped the namespace and worker as designed. The unexpected live exit
still has no specific shutdown reason. Capture a bounded reason code and
service state before teardown in the next isolated diagnostic.

The Pi egress owner now records fixed reasons for startup, forwarding,
firewall checks and proxy health. The disposable runner saves the reason,
service states, memory counters and aggregate ledger counts before teardown.
The ARM64 egress and proxy image is
`sha256:fd82cbf8551aa22a6a13aef012fe93563641ca9604a8f12097da74376e851e7f`.
With provider access blocked, stopping the disposable proxy produced
`proxy_health_unreachable`. The snapshot showed the namespace owner and
worker had exited and the turn ledger was empty. The reason for the previous
live exit remains unknown.

Both Chrome sessions passed Keycloak login, Pi admission and room re-entry
after reload with provider access blocked. The fixture allocated zero turns
and cleanup preserved the seven healthy base services. The next live review
packet is `/private/tmp/tk-pi-demo-52f849ee-egress-diagnostics/lean-review.json`.

The instrumented live run completed Alice's first Pi turn. The broker
persisted exactly `PI-ONE`, and both Chrome sessions rendered the same reply
event. The frozen input excluded both privacy canaries. The browser runner
counted the rendered reply and PatternFly's hidden screen-reader announcement
as two matching elements. Its exact-count check held Bob's submission. The
pre-teardown capture showed one completed turn, one reply, and all eight
fixture services running. Cleanup preserved all seven base container IDs.

The corrected browser runner counts exact text in rendered PatternFly message
rows. With provider access blocked, both browsers showed one rendered row for
each of two seeded fixture replies before and after reload. The turn ledger
stayed empty. The corresponding review packet is at
`/private/tmp/tk-pi-demo-52f849ee-rendered-replies/lean-review.json`.

### Accepted live fixture on December 1, 2026

The corrected runner completed two approved browser turns with separate
Keycloak identities. Alice used the Pi selector and received `PI-ONE`. Bob
used `@pi-agent` and received `PINE-27`, the codeword from Alice's earlier
message. Both browsers showed each reply exactly once before and after
reload and room re-entry. The broker stored two completed turns and two Pi
reply events. Both frozen inputs excluded the targeted and other-room
canaries. Cleanup removed the fixture and preserved seven healthy base
services with their original container IDs.

The private packet pinned the self-hosted model and endpoint. It retained
the worker, mediator and instrumented egress image IDs above.
The accepted local source changes are recorded in Pi worker commit
`f8773fb234bc194c2b38a41b14e3d5f5aed03e47` and platform commit
`fd0dea676c28558f0c4950436a6d00e0bcfe312f`.
The broker reply events were `a05ad943-922a-4942-b6ca-1b9db72c4ba1` and
`d9801480-4f2e-43d6-8293-9f06ec32a92c`. The packet directory holds the
browser evidence and database report. The next demo rehearsal pairs Pi with
the in-process Action Items Agent in one fixture room.

The retained regressions passed 32 gateway and Reference Agent tests,
37 Codex UI tests with one skipped, and 15 platform profile and schema tests.
Three additional composed Codex cleanup tests could not bind port 8080
because the running base gateway owns it.
