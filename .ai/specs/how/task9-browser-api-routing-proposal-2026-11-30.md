# Task 9 browser conversation-API routing correction — 2026-11-30

## Status and authority

Approved by the maintainer with “approved” after review of this exact scoped
correction, provider-free tests and local UI-only rebuild. The maintainer earlier approved the exact
[provider-isolated browser window](task9-acceptance-resumption-2026-11-30.md#proposed-next-browser-packet).
Its preflight found a missing UI proxy route before startup. That approval fixes
the original images and does not authorize changing nginx or substituting an
image. No admission deadline was started, and Codex/mediator remain off.

Approval of this proposal authorizes the narrow local specification amendment,
implementation, provider-free tests and local UI-image rebuild described below.
It does not authorize source publication, registry publication, a changed-image
activation, provider/model/tool calls, migration or aggregate Task 9 acceptance.
After verification, present the new exact UI image/source and updated window
packet for changed-input activation review.

Governing sources: [Codex requirements](../what/codex-chat-agent.md),
[Decision 009](../decisions/009-codex-chat-agent.md),
[Task 9 acceptance matrix](task9-packaged-acceptance-2026-11-20.md#acceptance-matrix),
[platform implementation design](https://github.com/thoughtkhoral/thought-khoral-platform/blob/main/.ai/specs/how/implementation.md),
[platform Codex design](https://github.com/thoughtkhoral/thought-khoral-platform/blob/main/.ai/specs/how/codex-local-service.md)
and [specification-first operating rule](spec-authoring-roadmap.md).

## Reproduced failure and cause

Unauthenticated GETs to both `/models` and `/defaults` under
`/api/agent-conversations/v1/rooms/{room}/agents/{agent}` produce:

| Entry point | Observed result |
| --- | --- |
| Browser UI origin, `http://localhost:8082` | HTTP 200, `text/html`, 474-byte SPA index |
| Direct broker, `http://localhost:8080` | HTTP 401, `application/json`, `authentication_required` |

The [retained report](../../../docs/task9-browser-window-2026-11-30.md) and
[receipt](../../../docs/evidence/task9-browser-window-2026-11-30.json) name exact
images and response digests. These GETs allocate no Codex work and use no token.

The deployed nginx configuration matches platform `60ec83c`: it has a WebSocket
`/ws` proxy and an SPA fallback, but no conversation HTTP location. The bootstrap
does not provide an alternate `socketUrl`. The UI's
`src/features/room/conversationApi.ts` therefore derives the HTTP API origin from
`window.location.origin`, which is the UI origin. Requests fall into
`try_files $uri $uri/ /index.html` instead of reaching the broker. This is a
platform packaging/routing defect, independent of model availability or admission.

## Owning files and scope

The platform repository owns this correction. Before runtime edits, amend its
`.ai/specs/how/implementation.md` and `.ai/specs/how/codex-local-service.md`, add
the bounded test/rebuild procedure to its specification index, and link this
root authorization. Existing product requirements already require the HTTP
conversation API and browser controls; no What, wire schema or durable ownership
decision changes are proposed.

| File | Change |
| --- | --- |
| Platform `ui/nginx.conf` | Add only the existing public conversation HTTP prefix proxy |
| Platform `scripts/tests/ui-conversation-proxy.py` | Real nginx/package regression with isolated synthetic upstream |
| Platform `scripts/tests/ui-conversation-proxy-interruption.py` | Verify SIGTERM/SIGINT cleanup at startup and normal teardown |
| Platform owning How/index and `docs/codex-verification.md` | Record route, exact test/build evidence and acceptance limits |
| Root current plan/status and dated evidence | Record verified candidate source/UI image and proposed next window |

Proposed nginx addition, before the SPA fallback:

```nginx
    location /api/agent-conversations/v1/ {
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header Origin $http_origin;
        proxy_set_header Authorization $http_authorization;
        proxy_pass http://thought-khoral-room-gateway:8080;
    }
```

The `proxy_pass` has no URI component: preserve the complete existing API path
and query. Forward the bearer header; keep authorization and admission checks
in the broker. Do not add a generic `/api` or `/internal` proxy, change WebSocket
handling, redirect the browser directly to port 8080, relax CORS/authentication,
log credentials, add model access or change application behavior.

Keep the previously observed nginx upstream-cache issue as an operational
recovery requirement: after gateway recreation/address change, validate/reload
nginx and verify the WebSocket path. Dynamic-DNS redesign is outside this patch.

## Provider-free verification sequence

1. Create an isolated platform candidate checkout from clean
   `60ec83c06b1e4bbffcd5bdd69aee6575608e5e3a`. Keep canonical runtime checkouts and
   all historical profile/image bytes unchanged. Apply owning specification
   amendments before runtime edits under this approval.
2. Add the real nginx regression and first run it against the current production
   UI image `sha256:05a28c0bc46bfa1d22b71f497981e4a8ad7cfbe01d6e609e7a291fe6cefb92cc`.
   The conversation-route assertion must fail with the reproduced HTML response;
   retain that red result. Do not use a regex-only configuration test as proof.
3. Test with a disposable internal-only network, an exact existing Python-capable
   fixture image as synthetic upstream aliased `thought-khoral-room-gateway`,
   and the actual nginx/UI image. Use only synthetic request bodies/tokens,
   unique owned resource names and loopback-only ephemeral published ports.
   Mount no real provider credential, runtime state or database volume.
4. Apply the nginx addition. Run `nginx -t` and the real proxy tests with the
   candidate configuration. Require models/defaults path and query preservation,
   method/body forwarding and exact synthetic Authorization forwarding. Require
   the synthetic upstream's JSON status/content-type/body to pass through.
5. Verify the existing `/ws` route still forwards its path/upgrade headers, static
   UI content still loads, and `/internal/agent-conversations/...` is not forwarded
   to the synthetic broker. Remove only owned test containers/network on success,
   assertion failure and interruption; retain classified failures.
6. Run the existing 54 offline profile/schema/historical guards, five Compose
   tests and applicable platform/root documentation/governance checks. No live
   runner, Codex startup or provider calls are part of these checks.
7. Build only the local production UI image using the existing
   `containers/ui.Containerfile`, candidate platform sources and clean UI input
   `29a940012adfeb796f59c5b89b00cab7a4d0df68`. Retain normal locked dependency
   installation and source/provenance checks. Do not alter the UI source revision,
   dependencies or contracts to obtain a build. Record actual build inputs,
   source commits, architecture, command/result and resulting immutable image ID.
8. Repeat the real nginx test against the built image's baked configuration,
   without a configuration bind override. A mounted-config result alone is not
   production-package evidence. Verify installed configuration bytes.
9. Prepare a new dated image override changing only the UI service image, layered
   after the original eleven-image override. Do not rewrite that historical file.
   The six component pins, worker package and both profile hashes remain fixed;
   the executing platform revision is measured separately as already designed.
10. Prepare the updated provider-isolated browser packet with actual candidate
    source/UI image identities and current private inputs. Keep activation,
    provider and tool approval fields false. Review the exact changed inputs
    before executing a fresh bounded browser window.

## Acceptance and rollback

The candidate is reviewable only after actual baked-image proxy tests pass,
owning specs/docs and exact source/image records agree, and owned test resources
are removed. Keep all existing seven base services available throughout local
correction tests; do not patch the running UI configuration or reload it with
candidate bytes. Rollback during preparation means retaining the original image
and leaving the current stack unchanged. Preserve database/native/mediator state.

This correction cannot accept P1/B1–B4 by itself. The next browser window still
needs actual admitted-stack checks and both human contexts; provider/live,
isolation, aggregate Task 9, registry release and production gates remain open.
