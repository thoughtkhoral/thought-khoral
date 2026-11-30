# Browser conversation routing correction — 2026-11-30

The approved platform correction is implemented and verified on local branch
`task9-browser-api-routing-20261130`, with production build source
`2106cbe72eebeed025b959e1e37a227c0038028a`. Canonical platform main is unchanged.
The [approved proposal](../.ai/specs/how/task9-browser-api-routing-proposal-2026-11-30.md)
governs scope; the [earlier preflight](task9-browser-window-2026-11-30.md) retains
the original failure.

The nginx change forwards only the existing public conversation HTTP prefix,
preserving path/query, method/body, bearer and Origin. Existing WebSocket/static
routing stays intact and `/internal` is not proxied. No contract, worker,
UI-component source, model policy or provider authority changed.

## Actual package evidence

| Check | Result |
| --- | --- |
| Original production UI image | Expected RED: HTML catalog/defaults and rejected POST; five failing assertions across seven tests |
| Candidate nginx configuration in actual UI image | Seven proxy scenarios passed |
| Final rebuilt image, no config bind override | Seven proxy scenarios passed; installed config SHA-256 matches reviewed candidate |
| SIGTERM/SIGINT at startup and normal teardown | All four interruption scenarios leave zero owned resources |
| Existing offline profile/schema/historical guards | 54 passed |
| Compose tests | Five passed |
| Independent read-only review | No actionable findings after teardown-interruption correction |

The test upstream is synthetic and isolated on an internal-only network.
Tests mount no real credentials or runtime state and remove only ownership-label
verified resources. Review identified an interruption during normal teardown;
the regression reproduced residual resources, an outer guard removed them, and
the corrected harness defers signals until cleanup completes. Both the RED and
GREEN receipts are retained, rather than relabeling the earlier failure.

The production UI build retained the existing Containerfile and locked commands.
Unchanged UI build stages reused their existing cache. UI source remains exactly
`29a940012adfeb796f59c5b89b00cab7a4d0df68`. Image architecture and provenance
labels were verified; installed nginx configuration SHA-256 is
`d7df341b8367c2367f2c2d38acd9569ec6420d55b14ed2f82e6996d47b9f3b23`.

New local UI image:

`sha256:685f3e5ab2af74be76a0855cf94e61e4d139b3fec9f085675d39aef46ce3b634`

The [new UI-only image override](evidence/task9-browser-ui-image-2026-11-30.json)
layers after the unchanged original eleven-image override. It changes only the
UI service image; both acceptance-profile hashes and all six component pins
remain unchanged. The [sanitized correction receipt](evidence/task9-browser-routing-correction-2026-11-30.json)
retains exact source/build/image identities and verification classifications.

The clean executing platform commit is
`b0bf95de7c706ac188819334af79b970298d0a30`; it adds only verification records
after build source `2106cbe`. The updated five-file Compose packet validates all
eleven image identities, exact packaged sources and internal-only provider
network settings. The fresh network remains absent. Updated packet SHA-256:
`145cb937d08df66c613d17cbd771d917b6019c8bc1491d3425e16c08994d9768`.
It is retained in owner-only durable storage outside Git with activation,
provider and tool flags false. The original packet is preserved unchanged.

## Remaining gate

The current seven-service base still uses its original images. Codex and mediator
remain off. No provider/model/tool call, source push/merge, registry publication,
database change or runtime image/configuration substitution occurred.

The next step is changed-input review of the bounded provider-isolated browser
window using this exact UI image and the clean corrected platform candidate.
Reuse the prepared durable private inputs, fixed 3,600-second admission limit,
fresh internal-only provider network and shutdown requirements from the
[window procedure](../.ai/specs/how/task9-acceptance-resumption-2026-11-30.md).
Keep provider/tool flags false. Do not use the previous frozen-image approval
as approval of this changed image. Real admitted-stack browser observations,
provider/live isolation and aggregate Task 9 remain open.
