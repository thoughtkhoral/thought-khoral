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
branches. The repository extraction checkpoint below tracks the corrected
ownership ahead of Task 4. The independent Pi worker and updated platform
profile passed the extraction checks. The standalone worker passed a live EnMaaS
turn. The room browser fixture used a loopback provider and synthetic signed
tokens. Task 4 tracks the full Compose path with Keycloak and live EnMaaS.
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

Full Compose browser acceptance with Keycloak identities and live EnMaaS
remains Task 4.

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
Task 4 will combine the reviewed standalone image, Keycloak fixture identities
and live EnMaaS in the packaged browser path.

## Task 4 — Live fixture acceptance

- [ ] Assemble a reviewed runtime packet with the exact fixture room and pinned
  EnMaaS endpoint. In the approved window, submit synthetic room turns through
  the browser and record the model identity, reply event, and runtime cleanup.
  Run existing Codex and Reference Agent regression checks and verify base
  recovery.
