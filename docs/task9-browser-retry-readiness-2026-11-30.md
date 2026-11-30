# Fresh browser-attempt readiness — 2026-11-30

The operator unlocked Safari's private window. Bob's fixture login, PKCE
callback and explicit room entry passed; the native accessibility roster shows
Alice and Bob both online in room `09301130-2026-4000-8000-000000000001`.
Password saving was declined. No room message, task or Codex turn was sent.
This resolves the private-browser prerequisite recorded in the
[failed-attempt report](task9-browser-activation-2026-11-30.md).

The fresh packet is prepared and validated, with activation/provider/tool flags
false and no admission deadline started. Its SHA-256 is
`05e6ab9f49d911fe04971e335228da41412948114e1962243ce00f5b6a1b7155`.
The [sanitized receipt](evidence/task9-browser-retry-readiness-2026-11-30.json)
records exact source/image/helper identities and verification results.

## Exact proposed inputs and scope

- Platform execution source remains
  `b0bf95de7c706ac188819334af79b970298d0a30`.
- UI image remains
  `sha256:685f3e5ab2af74be76a0855cf94e61e4d139b3fec9f085675d39aef46ce3b634`.
  All eleven exact local images/native architecture, schema readiness,
  credential separation and the five-file Compose render pass again.
- New provider network: `thought-khoral-codex-browser-provider-20261130-r2`,
  internal-only. The name is absent; no network was created during preparation.
  The failed attempt's network and evidence are preserved.
- The route inspector uses Python's standard-library Linux netlink API and
  `/sys`. Actual kernel dumping in the frozen image and six unsafe-route
  rejection cases pass. Complete two-interface route/isolation verification
  must still pass before proxy/worker/mediator startup.
- Packet, helper, supervisor and private Compose render are retained in owner-only
  durable storage outside Git under `routing-corrected-window-20261130-r2`.
  Reviewed state-copy inspection logic is embedded in the supervisor, avoiding
  dependency on the older temporary preparation script. No image/source changes
  or installations are needed.
- At approved startup, bind the current clean root revision, recheck both
  browser contexts, protected IDs/mounts and zero work, then set expiry once to
  startup plus 3,600 seconds. One supervisor owns controlled startup, continued
  checks, browser observation and verified shutdown/base recovery.
- Scope remains P1, B1 and the approved no-turn B2/B4 portions: no explicit
  Codex invocation, provider/model/tool call, migration, build/pull or source/image
  publication. Provider-capable/live and aggregate Task 9 remain separate gates.

The seven-service base remains running with its original UI image;
Codex/mediator remain off and PostgreSQL conversations/tasks are zero.
The [resumption procedure](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md#fresh-attempt-after-inspection-correction)
requires fresh activation review after the previous window closed. Do not reuse
or renew that deadline. This readiness record does not claim admitted-stack
browser acceptance.
