# Task 9 acceptance resumption — 2026-11-30

## Verified provider-isolated browser retry — 2026-12-01

The v3 retry closed successfully at 02:40 UTC. Its execution receipt recorded
exit code 0, verified base recovery and zero submitted Codex turns. Two fixture
humans passed the PKCE callback, room entry and reload, ordinary and targeted
message behavior, targeted Codex refusal, and initial defaults and disclosure.
Provider calls and tool probes were outside the reviewed window.

The earlier v3 attempt at 02:02 UTC stopped at `runtime-bindings` and verified
base recovery. The earlier r2 failure and offline hardening reports retain
their own scope. The operator receipts remain in local private storage. Live
Codex turns, Task 9 regression and acceptance review, registry-image release,
and production verification remain open.
[Acceptance procedure](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md) · [Supervisor verification](task9-browser-supervisor-offline-2026-11-30.md)

**Subsequent prerequisite execution:** all three composed cleanup scenarios now
pass, private inputs are prepared in durable storage, and Safari verifies two
independent fixture humans. The
[execution report](task9-prerequisites-2026-11-30.md) supersedes the initial
blocking observations below. Codex/mediator remain off; browser/live Task 9
acceptance still requires its separate window.

## Initial preparation checkpoint

The maintainer authorized proceeding with the project-review recommendation.
Historical regression inputs and current packaged source copies are restored;
54 offline guards and five Compose tests pass. The remaining cleanup, browser
and private-input prerequisites are explicit in the new
[resumption procedure](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md).
No runtime source, immutable profile, image, database or credential was changed.

## Restored reproducibility

Both historical temporary source trees contained directories only: zero regular
files or symlinks, including missing Git metadata and artifact files. All six
required historical commits were available in canonical local object stores.
Clean detached shared clones and the deterministic candidate artifact were
reconstructed without network access. Empty remnants were preserved privately.

The restored inputs now live under the ignored workspace directory
`.worktrees/task9-regression-inputs-20261130/`, with the historical two
`/private/tmp/codex-conversation-*` locations as compatibility symlinks. A second
run of the defaults suite passed after that move. Temporary compatibility links
can be recreated without losing the durable local copies. These checkouts still
depend on their canonical local object stores and are not release artifacts.

The rebuilt candidate archive and lock match the original anchors:

| Artifact | SHA-256 |
| --- | --- |
| Historical candidate archive | `fab59a486f6498b843467202debcb0768403bd57ba7dda41be2a01e5f23fdda8` |
| Historical candidate lock | `7914d32eae2487879a68405b5095a6b9aa91355f87529c43f4055844821902a9` |

Six separate acceptance checkouts were restored under
`.worktrees/task9-acceptance-inputs-20261130/`, with `sources.sh` and
`source-paths.json`. Actual packaged source preflight passed against the unchanged
compatibility profile and platform `60ec83c`. This was source verification only.
That local tree was retired on 2026-12-16; use the exact packaged-source commits
in the [acceptance resumption How](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md)
to rematerialize if needed.

## Checks and remaining prerequisites

| Check | Observation |
| --- | --- |
| Offline historical/profile/schema/compatibility guards | 54 passed, zero failed |
| Compose interpolation/generated arguments | Five passed |
| Existing database schema | Read-only check passed; migrations 0006/0007 ready |
| Historical composed cleanup scenarios | Three failed listener preflight: existing gateway occupies `127.0.0.1:8080`; intended cleanup/signal boundaries were not reached |
| Container inventory | Seven healthy base services; Codex/mediator remain stopped |
| Worker/platform remote main | Still `423d4e8` / `60ec83c` |
| Recorded worker CI | Both recorded runs still completed/success for `423d4e8` |
| Browser controller | Chrome connector denied DevTools-file access by macOS; in-app browser host unavailable |
| Old private operator inputs | Provider, invocation and catalog-bridge host files referenced by stopped containers are missing |
| Saved shell authentication | API credential available; its value was neither printed nor copied |

The cleanup suite uses fixed ports 8080/9091/9092 in its real composed fixture.
Do not stop the existing gateway implicitly to obtain a green result. Arrange
an exclusive test window or an appropriately isolated environment, then rerun
all three actual failure/SIGTERM/SIGINT scenarios. No cleanup defect is established
by a run that stops at listener preflight.

Restore browser access and private input consistency before reviewing activation.
Reuse saved shell provider authentication; no new API key is requested. Original
internal recipient credentials must be recovered or reprovisioning reviewed
against retained admission/recovery state before startup.

The new procedure uses explicit `packaged-v1.1-runtime-compat` selection and the
actual worker container name. It separates no-turn browser observations from
turn-dependent browser/live evidence and preserves native/network audit
requirements. Earlier readiness remains accepted within its original scope.
Task 9, browser/live, registry-image and production acceptance remain open.

The [sanitized receipt](evidence/task9-acceptance-resumption-2026-11-30.json)
records scope and exact source identities. The historical reports remain intact.
