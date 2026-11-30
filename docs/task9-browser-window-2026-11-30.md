# Approved browser window: preflight result — 2026-11-30

The maintainer approved the exact 60-minute provider-isolated no-turn browser
[window packet](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md#proposed-next-browser-packet).
Preflight found a routing defect before activation, so the admission deadline
was not started and Codex/mediator remain off. The seven-service base is unchanged.

Both unauthenticated models and defaults GETs return HTTP 200 with a 474-byte
HTML document through the UI origin (`localhost:8082`). Direct broker requests
(`localhost:8080`) return the expected HTTP 401 JSON `authentication_required`.
The UI response is its SPA fallback, not a broker response.

The actual deployed nginx configuration has only the `/ws` proxy and SPA fallback.
The UI bootstrap provides no alternate `socketUrl`, and the conversation client
derives its API origin from the UI origin. Consequently the browser's conversation
HTTP requests cannot reach the broker. Native/package and direct-broker evidence
had not verified this deployed same-origin path.

The [sanitized receipt](evidence/task9-browser-window-2026-11-30.json) retains
exact source/image identities, repeated models/defaults observations and response
hashes. No authentication token was used in the GETs, no Codex work was allocated,
no service configuration/image was changed and no provider/model/tool call occurred.
No new browser/admitted-stack acceptance is claimed by this failed preflight.

The [narrow correction proposal](../.ai/specs/how/task9-browser-api-routing-proposal-2026-11-30.md)
adds only `/api/agent-conversations/v1/` forwarding in the platform-owned nginx
configuration, with real nginx/package tests and a local rebuild of only the UI
image. Existing component/contract/worker pins remain fixed. It requires
specification approval before implementation; changed-image activation follows
its own exact-input review. No live patch or image substitution was performed
under the original frozen-image approval.
