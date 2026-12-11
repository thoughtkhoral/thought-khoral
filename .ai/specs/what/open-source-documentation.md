# Open-source organization documentation

## Status

Approved

## Purpose

Provide a durable public documentation structure for the ThoughtKhoral GitHub
organization and its independently versioned repositories. Documentation must
help a visitor understand the product, select the correct repository, assess
project maturity, run the MVP, and contribute through the issue-first workflow.

## Scope

The documentation system has three levels:

1. The organization profile explains the project at a glance and links to the
   product home.
2. The `thought-khoral` repository owns the project overview,
   [repository map](../../../docs/repository-map.md),
   [compatibility matrix](../../../docs/compatibility-matrix.md),
   [roadmap](../../../docs/roadmap.md), [workspace status](../../../docs/workspace-status.md),
   [usage and demo guide](../../../docs/usage-examples.md), and cross-project
   specifications.
3. Each component repository owns its setup, interfaces, operational behavior,
   tests, status, and component-specific contribution context.

The `.github` repository supplies shared contribution, security, support,
issue-template, pull-request-template, and community-health defaults.

## Acceptance criteria

1. The organization profile links to the product home and the repository map.
2. The product home identifies every organization repository, its purpose,
   lifecycle status, entrypoint, and dependency direction.
3. Status values use the controlled vocabulary defined by the project catalog.
4. All eight component repositories provide a public
   README with prerequisites, verification commands, compatibility boundaries,
   and links to local specifications.
5. Incubating repositories identify which local proof is implemented and which
   capabilities remain deferred; any future specification-only repository
   states that no runtime implementation is authorized.
6. Public contributors are directed to repository issue forms and the
   issue-first change-management decision.
7. Documentation links are checked in CI and generated content is clearly
   identified as derived from approved specifications. Links from this workspace
   (public docs and root specifications) to another organization repository must
   use absolute `https://github.com/thoughtkhoral/<repo>/...` URLs. Relative paths
   into sibling checkouts (`thought-khoral-*` directories listed in this
   repository's `.gitignore`) are forbidden: those trees are not published with
   this repository, so GitHub and CI readers without local siblings get broken
   links. The repository-reference check rejects those relative targets.
8. The workspace has a maintained current-state guide identifying canonical
   checkouts, prepared branches, published artifacts, exact acceptance inputs
   and the next open gates.
9. Each component owns a current `what/public-documentation.md` and a derived
   `docs/README.md` index mapping its pages to governing local specs. Repository
   READMEs link both. Requirements must cover the approved current implementation,
   not retain superseded scaffold-only or deterministic-only criteria.
10. Change documentation requirements first, then derive workspace and project
    pages. Preserve frozen runtime/profile/artifact inputs and historical anchors;
    use the exact preserved source snapshots after documentation HEADs advance.
    When deriving public pages from governing Hows, keep absolute published URLs
    for other repositories; do not rewrite them to local sibling-relative paths.
11. For each active integration, link the owning specification, verified
    component revisions and next acceptance gate from the workspace index. Each
    affected component must state which behavior ships in its canonical checkout
    and which behavior belongs to a prepared candidate. Attribute synthetic
    browser, packaged runtime and live provider results to the environments
    that produced them.
12. The demo guide identifies the agents and runtime profile used for each
    scenario. Date observations of the local stack and record what still needs
    a rehearsal. Keep combined-agent evidence distinct from individual worker
    acceptance. The guide must also:
    - Link the platform cold-start path (prerequisites, creating the external
      PostgreSQL volume when absent, `podman-compose` startup, smoke, fixture
      identities, and teardown that preserves the volume).
    - Name the Compose profile for each scenario (`compose.yaml`, the room v2
      multi-agent profile, `compose.pi.yaml`, and the Codex packaged profile).
    - Require cookie-isolated browser sessions for two humans, selection of
      mention targets from the `@` roster rather than free-typed unknown tokens,
      and a freshly minted room UUID when the preserved volume may already
      contain history for the sample room.
    - Distinguish a rehearsed running-image pin from a sibling-main rebuild, and
      record image-specific presenter workarounds only against the pinned image.
    - State whether the shared agent-gateway dispatcher is up or stopped on the
      observed base, and require starting `thought-khoral-agent-gateway` before
      any Reference Agent skill demo that needs that dispatcher. Do not prescribe
      the egress fail-stop recreate (`podman-compose ... --force-recreate`) when
      egress and the Reference Agent are already healthy; after cold start and
      smoke the dispatcher is already up.
    - Classify each scenario as a live click-path, a narrate-from-evidence
      walkthrough, or an open rehearsal; link operator guides for live overlays
      and do not present gated acceptance packets as ordinary demo scripts.
    - Record overlay ports, collisions with other fixtures, and how to stop a
      colliding Compose project before an overlay demo.
13. In both the root workspace README and the organization profile README,
    place `## What can be demonstrated` directly after the introduction and
    before `## Current implementation status`. Keep the profile summary brief
    and link to the workspace demo walkthroughs.
    Summarize what people can show with the current implementation, including
    tested interactions among multiple humans and agents in a shared room and
    in agent-specific conversations within that room. Describe what participants
    do and see, cite the relevant evidence, and identify any profile
    prerequisites or joint rehearsals still needed. Label live, synthetic, and
    provider-isolated evidence where applicable. Each bullet states the profile
    or port (base `8082`, room v2 `18082`, or a separate Pi/Codex fixture) and
    whether that path is inactive or still needs a joint rehearsal on the
    observed base stack.
14. Every version of `## Current implementation status` in either README
    includes a visible `Generated YYYY-MM-DD` line immediately below its
    heading. Use the date the section text was written or refreshed. Keep the
    original dates when citing tests, acceptance runs, or stack observations.


## Current verification status

The repository-reference and specification-hierarchy scripts run locally. The
organization's link workflow checks relative links and organization `main`
file targets for all eight components, including the independent Pi and Codex
workers. The expanded workflow passed at organization revision `65ceffb`.
[Eight-component link run](https://github.com/thoughtkhoral/.github/actions/runs/46575157936)

The workflow runs on changes, manual dispatch and a weekly schedule. The first published push run
[passed on 2026-09-24](https://github.com/thoughtkhoral/.github/actions/runs/36036411140).
Third-party URLs and historical revision links are outside this check. The
repository map,
compatibility matrix, roadmap, organization profile, and component READMEs are
maintained documents, not outputs from a documentation generator. The
repository map identifies the catalog as its metadata source; no current
public page claims to be generated by CI.

Documentation audit checkpoint — 2026-11-19: the original organization checker
reproduced 55 unknown-Codex link failures on the current documentation set. The
existing three-file extension adds Codex to the workflow checkout list and
checker catalog, plus the README count; it changes no runtime or prose-generation
behavior. The extension passes all 995 links and four checker tests. It is adopted
unchanged for publication under the existing seven-component requirement so the
published gate can validate current docs. Publication completion is verified
separately; the worker retains its independent documentation gate as well.

Publication verified: organization `fabe4e3` publishes that exact extension and
profile refresh. Run `44604159724` passed against the project home and all seven
component repositories. The worker documentation/specification run `44604155429`
also passed at documentation revision `3f0318b`. The audit retains the run link
and distinguishes documentation validation from runtime acceptance.

## Explicit exclusions

This specification does not create a separate documentation website, replace
component specifications with prose, or permit generated documentation to
override an approved What, How, or Decision record.

## Current workspace documentation — 2026-11-20

The maintainer requested a source-first refresh including canonical checkouts
and prepared branches. The [workspace-state How](../how/workspace-state.md)
defines published versus local-source status and frozen-input preservation;
[the reconciliation audit](../how/documentation-reconciliation-2026-11-20.md)
maps those sources to maintained pages. No generator or runtime change is added.

## Documentation contracts and project indexes

The 2026-11-20 maintainer followup explicitly updates the documentation contracts
themselves. Each component's public-documentation What defines its current
maintained pages and acceptance criteria; its project documentation index and
README are derived from that contract. The root workspace guide links all eight
current component contracts and indexes, including the independent Pi repo.
