# GitHub organization publication

## Status

Approved

## Governing specifications

- [Open-source organization documentation](../what/open-source-documentation.md)
- [Issue-first contribution and change management](../decisions/004-contribution-and-change-management.md)
- [Workspace governance](../decisions/001-workspace-governance.md)

## Organization repository

`thoughtkhoral/.github` owns organization profile content and shared GitHub
community defaults. Its `profile/README.md` lists the eight component
repositories and distinguishes MVP components from incubating integrations.
It links to `thought-khoral` for the maintained project overview and repository map.
It does not own product architecture, runtime specifications, contract
definitions, or cross-project generated reports.

## Content ownership

- Organization policies and templates: `.github`.
- Product specifications and repository catalog: `thought-khoral`.
- Protocol and schema documentation: `thought-khoral-contracts`.
- Runtime, UI, and platform operation: their respective repositories.
- Release notes: the repository that releases the artifact, with cross-project
  links maintained by `thought-khoral`.

## Publication rules

Every public repository has a README that states its purpose, status,
prerequisites, verification path, compatibility boundary, and specification
index. Every public repository also carries a root `LICENSE` file under
**Apache License 2.0**, consistent across the organization (see
[decision 011](../decisions/011-apache-2-0-organization-license.md)).
Cross-repository links use stable organization URLs. The product catalog
is the source of truth for repository purpose and lifecycle status; the public
map is a presentation of that metadata.

The repository-reference gate resolves relative specification targets against
each independent repository. It permits local docs-to-spec links within that
repository and rejects targets escaping it; cross-repository links use public
organization URLs. This path-resolution check requires Python 3.10 or later and
has a behavioral regression test for both local and parent/sibling targets.

Shared workflows may validate Markdown links, repository-catalog entries,
required public files, and generated-content markers. They must not silently
change specifications or implementation code.

The organization documentation workflow checks out the project home and all
eight component repositories, tests its link checker, and validates
relative Markdown targets plus `github.com/thoughtkhoral` repository links to
the current `main` file tree. It runs for organization push and pull requests,
on manual dispatch, and weekly so links changed in other repositories are
rechecked. Third-party URLs and links to historical non-`main` revisions are
outside this deterministic workspace check. The eight-component workflow passed
at organization revision `65ceffb`. [Verification run](https://github.com/thoughtkhoral/.github/actions/runs/46575157936)

Implementation attribution — 2026-11-19: the seven-component coverage includes
Codex. The original published checker lists six and reproduces 55 unknown-Codex
failures against the current docs. The existing workflow/checker extension
(plus its README count) is reviewed and adopted unchanged to satisfy the already
approved coverage. Its 995-link validation and four checker tests pass. Commit
the source checkpoint before publishing that extension; no runtime, artifact
generation or documentation-rewriting authority is added.

Publication is now verified at organization `fabe4e3`: documentation run
`44604159724` passed with the seventh component checked out and recognized.
The previously recorded six-component failure is historical, not current
published coverage. Product/runtime release gates are unchanged.

The Codex agent is an independently versioned repository with approved
specifications, a provider-free worker runtime, Apache 2.0 licensing, and an
independent documentation check. Its reviewed conversation integration is
published to component `main` branches. The 2026-11-19 worker/platform maintenance
is also published; native Linux worker runtime/package-policy acceptance is
recorded in the [coordinated plan](codex-room-conversations-implementation-plan.md).
The v1.1 defaults artifact is now published and freshly downloaded bytes verify.
Released consumers and a packaged profile are verified locally on separate
branches. Their publication/integration, full Codex packaged-stack/browser/live
verification, image publication and production acceptance remain separate.

## Verification

Before a repository is made public or changes lifecycle status, maintainers
verify its README, issue routing, security reporting path, local specification
index, links to the product catalog, and applicable build/test commands.
