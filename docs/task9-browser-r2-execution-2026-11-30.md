# Fresh browser window: partial evidence and supervision audit — 2026-11-30

The approved fresh window reached the real admitted UI, but the attempt is
**incomplete**. The operator supervisor incorrectly required a container
healthcheck from the mediator, which has none. It stopped the opt-in services;
its recovery then failed to remove a namespace container because the stopped
mediator still depended on it. Manual exact-ID recovery restored and verified
the original seven-service base. These are operator-supervisor defects, not
newly established product failures.

The [sanitized execution receipt](evidence/task9-browser-r2-execution-2026-11-30.json)
retains the failed supervisor result and successful manual recovery separately.
It does not relabel automatic recovery as successful.

## Actual evidence and limits

Execution bound root `a757007`, platform
`b0bf95de7c706ac188819334af79b970298d0a30` and proposed packet SHA-256
`05e6ab9f49d911fe04971e335228da41412948114e1962243ce00f5b6a1b7155`.
The reviewed UI image remained
`sha256:685f3e5ab2af74be76a0855cf94e61e4d139b3fec9f085675d39aef46ce3b634`.
All eleven services started after initial actual kernel route inspection on the
two internal networks. The fixed expiry was **18:18:56.463284 UTC**, set once
at **17:18:56.463284 UTC**. The supervisor ended at **17:21:56.065866 UTC**;
manual recovery completed at **17:23:36.155511 UTC**, before expiry. The window
was not renewed or restarted.

Safari's private Bob context reloaded and explicitly entered the room. Native
accessibility output and a controller screenshot showed:

- `connected`, with Alice and Bob both online;
- `Session: not started`;
- model `GPT-6.1-Sol` and selected pair `gpt-6.1-sol / effort-medium`;
- all six effort choices;
- shared-room/direct-human-addressing/history/settings disclosure;
- active settings unconfirmed/unavailable and context estimate unavailable.

No message, agent task or Codex turn was submitted. Further browser scenarios
stopped when the supervisor mismatch was identified. Full two-human PKCE/reload,
ordinary/targeted noninvocation, targeted Codex refusal, New/default restoration
and runtime-confirmed settings were not completed. Exact complete runtime
identity/policy sampling did not reach its intended gate. P1/B1–B4 therefore
remain open; partial control visibility cannot accept their full matrix rows.

The original UI/API package tests retain their earlier scope. The observed
controls are useful integration evidence but do not replace those missing checks.
Provider/tool authority stayed false. No provider/model/tool call was requested
by the operator; an independent provider-request counter was not retained, so
the receipt does not present its initialized zero as measured telemetry.

## Verified recovery

Manual recovery captured current owned IDs, removed stopped dependents before
namespace owners without volume removal, and recreated only the seven explicit
base services from the original immutable image override. All seven are healthy.
PostgreSQL, Keycloak and memory retain the exact protected IDs and mounts.
PostgreSQL conversations/tasks, copied worker conversations/receipts and
mediator pending recovery are zero. Codex/mediator containers are absent.

Nginx validated/reloaded unchanged base configuration; UI and Keycloak return
HTTP 200. Bob's real browser reload and explicit reentry show `connected`, both
fixture humans online and ordinary chat controls with no Codex controls. This
adds actual WebSocket/browser recovery evidence beyond the HTTP checks.

No protected volume replacement, migration, product-runtime source change,
source/image publication or further activation occurred.

## Plan modification

Independent read-only review found additional defects in final-sample failure
handling, fixed-deadline enforcement, effective firewall validation, executing
Compose validation, route-dump completeness and readiness/counter reporting.
The full prioritized findings are retained in the receipt.

The next work must be the
[provider-free supervisor hardening plan](../.ai/specs/how/task9-browser-supervisor-hardening-2026-11-30.md),
followed by independent review. No further activation packet is presented as
ready. The previous real-kernel helper test covered command availability and
selected route cases; it was insufficient to validate the entire lifecycle.
Provider/live and aggregate Task 9 acceptance remain open.
