# Task 9 prerequisite execution — 2026-11-30

The maintainer authorized “proceed with prequisites” after reviewing the
[resumption report](task9-acceptance-resumption-2026-11-30.md).
The three blocking prerequisites are resolved: composed cleanup passes, private
recipient inputs are prepared and verified, and real-browser control works
through Safari. The [updated procedure](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md)
records the exact next browser-only activation proposal. Codex and mediator
remain off; no model/provider/tool call occurred.

## Cleanup window and base recovery

The historical fixture built successfully with locked offline dependencies
before interruption. A supervisor and independent deadline watchdog captured
the exact gateway container, stopped only that container, ran the three existing
cleanup scenarios serially and restarted the same gateway. Failure injection,
SIGTERM and SIGINT cases all passed: three tests, zero failures. The supervised
window ran from 15:14:46.083 to 15:16:22.367 UTC (96.284 seconds).

The same seven base container IDs were retained, and the other six containers
were not stopped. Database and runtime volumes were not removed or replaced.
The checks used the existing provider-free fake-native fixture; they establish
cleanup behavior for that fixture, not live Codex acceptance.

Restoring container health exposed a separate operational issue: the gateway's
address changed from `10.89.3.15` to `10.89.3.17`, while nginx retained the old
upstream and returned WebSocket HTTP 502. Actual gateway/DNS observations matched
the new address. `nginx -t` passed; reloading the unchanged configuration in the
existing UI container restored real browser connections. The UI container was
not restarted, and no image, configuration file or runtime source was changed.
The browser path recovered after the reload at 15:19:52 UTC; container health
alone had not established full browser recovery at the end of the 96-second window.
Future gateway recovery must verify this path as well as container health.

## Private inputs and state

The original missing bridge file could not be read through its stale mount.
Its exact already-loaded value was recovered privately from the running gateway
process and restored for that container's restart. Saved shell API authentication
supplied the provider credential; no new provider key or host session import
was needed. The original invocation credential could not be recovered from the
stopped recipients. After zero-work checks, a distinct replacement was prepared
under the authorized prerequisite scope and remains inactive pending activation
review.

All three private inputs are separated, owner-only and retained in durable local
state outside every Git worktree. No credential values or private paths are
included in this public report. Original runtime state was not reset:

- Worker SQLite and WAL/SHM were copied from a read-only mount into private
  tmpfs; queries ran only on the copy. Source sizes/mtimes stayed unchanged.
  Conversations and receipts both count zero.
- Mediator state contains zero pending recovery records.
- Read-only PostgreSQL checks before and after preparation show zero Codex
  conversations/tasks. Existing state ownership and modes match requirements.

All eleven exact service images are present with native ARM64 architecture.
The exact worker image passes actual `--verify-package` and wrapper `--check`.
Worker, mediator and broker recipient checks pass against the final durable
credential paths. The latter checks use disposable network-none containers and
a new removable scratch state volume; original writable state is not mounted.
Actual host-wrapper Compose rendering also passes. All owned probes and the
scratch volume are removed.

## Browser prerequisite

Safari **27.2**, build `22625.2.8.11.9`, is controllable through native accessibility
APIs. Alice authenticated in a normal context and Bob authenticated in a private
context through the real local Keycloak PKCE pages. Both explicitly entered
the same dedicated fixture room; the rendered roster showed both identities
and a connected state. Alice's reload and explicit reentry also passed.
Password-saving prompts were declined. No chat message or agent task was sent.

The Chrome connector remains blocked by macOS DevTools-file permissions and the
in-app host remains unavailable. Safari resolves the browser-control prerequisite
without changing those permissions or browser security settings. These base-stack
observations are preliminary browser evidence; they do not accept B1–B4 against
an activated Codex stack or close aggregate Task 9.

## Next gate

The exact proposed provider-isolated no-turn browser packet and its four-file
Compose render are prepared privately, with activation/provider/tool flags false.
Its SHA-256 and bounded scope appear in the
[review section](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md#proposed-next-browser-packet).
No admission expiry was renewed and no provider network was reconnected.
Recheck current state and bind the final executing root source before startup.

The next work is review/approval of that bounded browser window, followed later
by separately approved live-provider/isolation verification. Task 9, registry-image
release and production acceptance remain open. The
[sanitized receipt](evidence/task9-prerequisites-2026-11-30.json) retains exact
source/profile/image identities, test results and scoped observations.
