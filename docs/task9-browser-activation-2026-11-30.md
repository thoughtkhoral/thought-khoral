# Routing-corrected browser activation attempt — 2026-11-30

The approved attempt stopped during actual namespace route inspection, before
starting the proxy, worker, mediator or corrected UI. The operator inspection
used `ip`, which is absent from the frozen proxy/namespace image. This is a
measurement failure; actual route isolation was not proven and browser
acceptance did not run. The supervisor restored the deterministic base.

The [sanitized receipt](evidence/task9-browser-activation-2026-11-30.json)
retains classified evidence. The earlier
[UI correction evidence](task9-browser-routing-correction-2026-11-30.md)
remains valid within its provider-free package-test scope.

## Exact execution and recovery

- Root execution revision: `1879000` on the local documentation branch.
- Platform: `b0bf95de7c706ac188819334af79b970298d0a30`.
- Approved proposed packet SHA-256:
  `145cb937d08df66c613d17cbd771d917b6019c8bc1491d3425e16c08994d9768`.
- Fixed window began at **16:37:57.403120 UTC**; expiry was set once to
  **17:37:57.403120 UTC**. Shutdown/recovery finished at **16:38:47.123112 UTC**,
  after 49.720 seconds. The window was not renewed or restarted.
- Source/schema/credential/image checks and stopped-state snapshots passed
  before controlled recreation. Only the Codex namespace owner started; its
  network metadata was internal, but the missing executable prevented actual
  route proof. Metadata alone is not accepted as isolation evidence.
- All seven base services are healthy. PostgreSQL, Keycloak and memory retain
  their exact protected container IDs and mounts. Base dependents were recreated
  with the original exact images; the rebuilt UI was never started.
- Codex namespace owner is stopped; proxy, worker and mediator were not started.
  PostgreSQL conversations/tasks, copied worker conversations/receipts and
  mediator recovery are zero. No provider/model/tool call or explicit Codex turn
  occurred. No protected volume was replaced or migrated.
- Nginx validated/reloaded unchanged base configuration; UI and Keycloak return
  HTTP 200. Safari Alice reload and explicit room reentry show `connected`.
  No message or agent task was sent.

## Prepared inspection correction and next gate

The private operational inspector now uses Python's standard-library Linux
`NETLINK_ROUTE` interface, collecting routes across all tables, addresses and
policy rules, plus `/sys` interface identities. It rejects default unicast,
gateway, via, multipath and encapsulated routes. It requires no external `ip`
command and does not change the frozen image or any product source.

A disposable read-only, capability-free, network-none container using the exact
proxy image successfully read the actual kernel data and rejected all six
synthetic unsafe-route cases. The probe was removed. This proves the helper
works in the image; actual two-interface namespace isolation remains unverified.
The failed supervisor and its private log are retained separately.

Safari has since locked the private fixture window. The operator must unlock it
using Mac authentication, without changing security settings, before repeating
the independent-human browser prerequisite. A fresh bounded attempt then needs
its own exact packet/network and activation review under the
[approved procedure](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md).
Do not reuse the failed window's deadline or count base recovery as admitted-stack
browser acceptance. Provider/live, isolation and aggregate Task 9 remain open.
