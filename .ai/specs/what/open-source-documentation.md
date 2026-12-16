# Open-source organization documentation

## Status

Approved

## Purpose

Provide a durable public documentation structure for the ThoughtKhoral GitHub
organization and its independently versioned repositories. Documentation must
help a visitor understand the conference-room product concept, select the
correct repository, assess project maturity, distinguish ambition from current
proof, run or narrate the MVP demos, and contribute ideas through the
issue-first workflow (without requiring code contribution as the primary path).

## Scope

The documentation system has three levels:

1. The organization profile explains the project at a glance and links to the
   product home.
2. The `thought-khoral` repository owns the project overview,
   [concept and engagement orientation](../../../docs/concept-and-engagement.md),
   [repository map](../../../docs/repository-map.md),
   [compatibility matrix](../../../docs/compatibility-matrix.md),
   [human and agent capability checklist](../../../docs/human-agent-capabilities.md),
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
   and links to local specifications. The project home, each of the eight
   component repositories, and the organization `.github` repository include a
   root `LICENSE` file under Apache License 2.0 per
   [decision 011](../decisions/011-apache-2-0-organization-license.md).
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
    after the introduction place sections in this order: (a) a short concept
    section that states the many-human and many-agent conference-room ambition
    and links the
    [concept and engagement](../../../docs/concept-and-engagement.md)
    orientation, (b) `## What can be demonstrated`, (c) `## Current
    implementation status`. Keep the profile summary brief and link to the
    workspace demo walkthroughs. Do not lead the product home with operator
    resumption chronology or implementation-plan evidence walls.
    Summarize what people can show with the current implementation, including
    tested interactions among multiple humans and agents in a shared room and
    in agent-specific conversations within that room. Describe what participants
    do and see, cite the relevant evidence, and identify any profile
    prerequisites or joint rehearsals still needed. Label live, synthetic, and
    provider-isolated evidence where applicable. Each bullet states the profile
    or port (base `8082`, room v2 `18082`, or a separate Pi/Codex fixture) and
    whether that path is inactive or still needs a joint rehearsal on the
    observed base stack. Label reference integrations as demos of the room
    pattern, not as the full conference-room ambition.
14. Every version of `## Current implementation status` in either README
    includes a visible `Generated YYYY-MM-DD` line immediately below its
    heading. Use the date the section text was written or refreshed. Keep the
    original dates when citing tests, acceptance runs, or stack observations.
15. The product home maintains a human and agent capability checklist at
    [docs/human-agent-capabilities.md](../../../docs/human-agent-capabilities.md)
    that orients visitors on who may perform which room tasks and what is
    available now versus later. The page must:
    - Open with the product rule that only a human transition activates a
      decision; agents inform and do not authorize.
    - Use this availability vocabulary in every capability row: **Now (base)**
      (default local MVP), **Now (opt-in)** (room v2, Pi, or Codex profile),
      **Partial / gated** (implemented path with open acceptance), **Planned**
      (roadmap direction; not a release promise), and **Deferred / out of
      scope** (for example remote admission, MCP, or agent-activated
      decisions).
    - Present separate tables for human tasks and agent tasks. Human rows cover
      room entry, messaging (room-wide and targeted), the `/decisions`
      lifecycle, invoking allowed agents, and inspecting citations or replay.
      Agent rows cover each admitted or deferred agent class (Action Items,
      Reference, Brief, Pi, Codex, and external/MCP), including invoke path,
      context scope, write surface, and hard cannots (activate decisions, read
      the room database, see unauthorized targeted content, or self-admit).
    - Derive rows only from approved room, agent, decision, and documentation
      specifications and from the capability roadmap; invent no new product
      claims. Link evidence and how-to paths rather than duplicating Task 9 or
      rehearsal walls.
    - Distinguish this checklist from the compatibility matrix (contract and
      component boundaries) and the roadmap (system capability gates). Link the
      checklist from the product-home Start here list, the project overview, and
      the roadmap.
16. The product home maintains a concept and engagement orientation at
    [docs/concept-and-engagement.md](../../../docs/concept-and-engagement.md)
    aimed at people who may promote the concept and contribute ideas through
    the issue-first workflow—not at recruiting traditional code contributors as
    the primary audience. The page must:
    - State the high-level problem as actively engaging many humans and many
      agents in one shared room, analogous to a traditional conference room,
      to define goal(s) and work out how to meet them.
    - Describe the intended goal model as direction: a goal is advanced by many
      decisions; some decisions may be shared across goals; some goals may
      depend on other goals. Label today's human `/decisions` workflow as the
      current MVP mechanism under that ambition, not as a shipped goal graph.
    - Describe intended agent participation: domain experts (for example sales,
      marketing, engineering), general thinkers that contribute harness and
      model strengths for evaluation and research, and skill execution where
      admitted agents run portable skills (for example the open
      [Agent Skills](https://agentskills.io/home) pattern) using allowed room
      decisions, context, and history as inputs—so the platform need not invent
      a large set of bespoke agent products. State that reference integrations
      are provided for demos while broader admission and standards-based skills
      remain the preferred direction.
    - Restate trust rules: humans authorize normative context; agents inform and
      participate; provenance and scoped disclosure apply.
    - Separate **ambition** from **current proof** in plain language; link the
      capability checklist and demo guide for what is available now.
    - Make issue-based idea and refinement the primary contribution call to
      action, with links to the organization contribution guide and repository
      map; state that contributors need not write code or edit specifications
      directly. Point implementation plans and workspace-status chronology to a
      secondary “verify or resume work” path.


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
compatibility matrix, human and agent capability checklist, concept and
engagement orientation, roadmap, organization profile, and component READMEs
are maintained documents, not outputs from a documentation generator. The
repository map identifies the catalog as its metadata source; no current public
page claims to be generated by CI.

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
