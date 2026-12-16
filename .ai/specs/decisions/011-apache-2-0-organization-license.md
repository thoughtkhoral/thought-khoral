# 011 — Apache License 2.0 for the ThoughtKhoral organization

## Status

Accepted

## Context

Public ThoughtKhoral repositories must share one open-source license so
contributors and users can rely on a consistent grant. The independent Codex
and Pi agent repositories already publish Apache License 2.0. Other public
organization repositories lacked a root `LICENSE` file. Organization
publication and worker documentation already describe Apache 2.0 for those
agents.

## Decision

Every public repository under the `thoughtkhoral` GitHub organization—including
the project home (`thought-khoral`), all eight component repositories, and the
organization `.github` repository—uses **Apache License 2.0** as its project
license.

- Each such repository MUST contain a root `LICENSE` file whose text is the
  standard Apache License Version 2.0 (January 2004) used by the existing Codex
  and Pi agent repositories (byte-identical preferred).
- New public repositories in the organization MUST add that `LICENSE` before
  or with their first public release of content.
- Third-party dependency notices and vendored legal files remain separate from
  this project-license decision and continue under their own retention rules.
- This decision does not relicense third-party code or change dependency
  license review requirements in component Hows.

## Consequences

- Maintainers add or verify `LICENSE` on repositories that lack it.
- Organization publication and open-source documentation criteria require the
  file for public repos.
- GitHub license detection should report `Apache-2.0` for each public repo once
  the file is on the default branch.
