# ThoughtKhoral

ThoughtKhoral is a human-to-agent collaborative workspace in which people and
role-specific agents deliberate together while humans retain authority over
room context and decisions.

This repository is the cross-project governance and documentation home for the
ThoughtKhoral organization. Runtime components are maintained in independently
versioned repositories.

## Start here

- [Current workspace status and exact source checkouts](docs/workspace-status.md)
- [Two-human and multi-agent demos](docs/usage-examples.md#multi-human-demo-paths)
- [Pi room integration and live acceptance plan](.ai/specs/how/pi-room-integration-plan.md)
- [Verified Codex browser retry and remaining live gates](docs/task9-acceptance-resumption-2026-11-30.md#verified-provider-isolated-browser-retry--2026-12-01)
- [Current acceptance resumption and remaining prerequisites](docs/task9-acceptance-resumption-2026-11-30.md)
- [Completed prerequisite execution and next browser window](docs/task9-prerequisites-2026-11-30.md)
- [Earlier browser execution, recovery and supervision audit](docs/task9-browser-r2-execution-2026-11-30.md)
- [Fresh browser-attempt readiness and activation review](docs/task9-browser-retry-readiness-2026-11-30.md)
- [Earlier activation attempt and safe recovery](docs/task9-browser-activation-2026-11-30.md)
- [Verified local routing correction and next activation packet](docs/task9-browser-routing-correction-2026-11-30.md)
- [Original browser-window preflight](docs/task9-browser-window-2026-11-30.md)
- [Completed database maintenance](docs/task9-database-upgrade-2026-11-25.md)
- [Corrected startup subchecks and open stability gate](docs/task9-corrected-startup-2026-11-25.md)
- [Passed provider-isolated timed readiness](docs/task9-readiness-renewal-2026-11-25.md)
- [Published compatibility source integration and CI](docs/task9-compatibility-integration-2026-11-25.md)
- [Latest local firewall correction and verification](docs/task9-loopback-health-2026-11-24.md)
- [Approved local runtime compatibility correction](docs/task9-runtime-compatibility-2026-11-23.md)
- [Earlier activation failure and remaining acceptance](docs/task9-activation-2026-11-23.md)
- [Integrated sources, built images and operator preflight](docs/task9-integration-preflight-2026-11-23.md)
- [Workspace documentation requirements](.ai/specs/what/open-source-documentation.md)
- [Individual project documentation and source contracts](docs/workspace-status.md#project-documentation)
- [Released consumers and packaged-profile preparation](docs/task9-packaged-profile-preparation-2026-11-20.md)
- [Project overview](docs/project-overview.md)
- [Codex room conversations: cross-project status](docs/codex-conversation-status.md)
- [Historical resumption checks and corrections: 2026-11-19](docs/resumption-status-2026-11-19.md)
- [Usage examples](docs/usage-examples.md)
- [Architecture: current and possible future boundaries](docs/architecture.md)
- [Repository map](docs/repository-map.md)
- [Compatibility matrix](docs/compatibility-matrix.md)
- [Capability roadmap](docs/roadmap.md)
- [Project specifications](.ai/specs/README.md)
- [Maintenance specification audit and change traceability](.ai/specs/how/spec-driven-maintenance-audit-2026-11-19.md)
- [Contribution workflow](https://github.com/thoughtkhoral/.github/blob/main/CONTRIBUTING.md)
- [Contracts and protocol](https://github.com/thoughtkhoral/thought-khoral-contracts)
- [Local MVP platform](https://github.com/thoughtkhoral/thought-khoral-platform)

The current MVP proves an authenticated governed room, real-time room events,
known-participant `@` mentions with room-wide or targeted delivery, and a human
`/decisions` workflow for governed creation, editing, confirmation, dismissal,
and audited deletion. The facilitator port remains available for later derived
drafts but no longer parses `Decision:` chat prefixes. An incubating
memory-engine proof and a locally controlled deterministic A2A reference
integration are also in development.

A separate, experimental Codex conversation POC spans the contracts, room
gateway, agent gateway, worker, UI, and opt-in platform packaging. Its
provider-free worker, synthetic integration and native AMD64/ARM64 worker
runtime and package evidence are recorded. The provider-isolated browser retry
passed with two fixture humans. The live-turn matrix and aggregate Task 9
acceptance remain open. [Codex cross-project status](docs/codex-conversation-status.md)

Pi is a second experimental harness. Its independent repository owns the
SDK worker and image, and the platform composes that image. The standalone
worker passed a live EnMaaS turn, and two fixture humans passed
shared-room browser testing with a mock provider. Full Compose browser
acceptance with Keycloak and live EnMaaS is next. [Pi room design](.ai/specs/how/pi-room-integration.md)

Conversation v1.1.0 is published. Its release tooling, released-defaults broker/UI
consumers and exact packaged acceptance profile are integrated and pushed to
their canonical mains. Nine production images are built; private operator
configuration now reuses existing shell Codex authentication and passes actual
state/credential/Compose preflight. Authorized startup then exposed adapter,
packaging and database-readiness blockers. Seven services remain running and the
UI is reachable; Codex is disabled. No model turn was requested. The
[activation report](docs/task9-activation-2026-11-23.md) records the failed P1 gate
and compatibility correction subsequently approved for local implementation.
The [correction report](docs/task9-runtime-compatibility-2026-11-23.md) tracks
isolated fixes and package evidence. The separately approved
[database maintenance](docs/task9-database-upgrade-2026-11-25.md) is now complete,
with data and permissions preserved. Subsequent corrected startup and
authenticated catalog/default checks passed with provider access blocked. The
[latest timed report](docs/task9-readiness-renewal-2026-11-25.md) closes the
provider-isolated stability gate. Codex and mediator are off after the check, and
seven base services are healthy. The [compatibility source update](docs/task9-compatibility-integration-2026-11-25.md)
is now integrated and pushed to canonical mains. Browser/provider/Task 9
acceptance remain open.
The [workspace guide](docs/workspace-status.md) distinguishes current
integration commits from frozen acceptance inputs and remaining gates.

## Specification-first project

Accepted issues become the input to maintainer-authored specification changes.
Implementation and supporting documentation follow the approved specifications;
see the [specification index](.ai/specs/README.md) and the organization
[contribution policy](https://github.com/thoughtkhoral/.github/blob/main/CONTRIBUTING.md).
