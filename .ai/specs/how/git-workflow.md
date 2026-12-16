# Git workflow and repository maintenance

This policy applies to the workspace, its independently versioned components,
and the organization documentation repository. Component specifications supply
their own test, compatibility and release gates. Follow the workspace governance
process for an exception to a parent rule.
[Workspace governance](../decisions/001-workspace-governance.md) · [Contribution decision](../decisions/004-contribution-and-change-management.md)

## Start and verify a change

- Start in the repository that owns the change. Confirm the working tree,
  current branch and upstream. Fetch the owning repository's `origin` and
  branch from the current `origin/main` for routine work.
- Use one short-lived topic branch per coherent change and link its PR to the
  governing issue and specification. If work needs an isolated checkout, use
  an identifiable worktree in the workspace's ignored `.worktrees/` directory
  or an isolated location chosen for that task. Record its owner and purpose in
  the work item or PR.
- For cross-repository changes, record which PRs depend on one another and which
  producer revisions each consumer verifies. Land changes in dependency order.
  Keep published contract versions and release inputs pinned to their approved
  revisions.
- Verify the reviewed change against the intended base. Record the checks and
  the tested commit or tree in the PR. Recheck affected gates when conflict
  resolution or a base change alters the tested result. A source merge follows
  its own approval and verification. Deployment, release and live acceptance
  follow their applicable specifications.

## Merge and close out

Use a PR to merge into `main`. Squash is a fit for a routine change with no
downstream dependency on its intermediate commit IDs. Use a merge that
preserves ancestry, or preserve the exact commits in a durable reference,
when a release, downstream repository or acceptance record needs those
identities. The PR records the merge result and any retained source.

Before merging, the maintainer checks for dependent PRs, CI or release jobs,
and links that use the remote topic branch. If a dependency remains, record
the retention exception and protect the source branch from automatic deletion,
or move the dependency to a durable reference before merging. After merging,
verify the result on the intended base and retire the remote branch if its
dependencies have cleared and GitHub has not already deleted it.
[GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow) · [GitHub merge methods](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github)

Each checkout owner closes out their own local copy. Before removal, check for
tracked changes, untracked files, valuable ignored files, stashes or unique
commits, active builds and serving processes, and container bind mounts.
Preserve needed work and evidence before removing the checkout.

1. Inspect with `git status --short --branch`, `git branch -vv`, and
   `git worktree list --porcelain`.
2. Remove a clean and unused linked checkout with `git worktree remove <path>`.
   For a missing checkout, inspect `git worktree prune --dry-run --verbose`
   before pruning its registration.
3. Verify that the PR landed on `main` and check the candidate against the
   current `origin/main`. Use `git branch -d <branch>` for merged local
   branches. Git can use the configured upstream for its deletion check.
   For squash or rebase merges, verify the merged PR and preserve any exact
   commits needed before a targeted deletion that bypasses the ancestry check.
4. Refresh remote-tracking branches with `git fetch --prune origin` in the
   owning repository. Release tags follow their own retention policy.
   On clean local `main`, fast-forward with `git merge --ff-only origin/main`.

[Git worktree](https://git-scm.com/docs/git-worktree) · [Git branch](https://git-scm.com/docs/git-branch) · [Git fetch](https://git-scm.com/docs/git-fetch)

## Retain evidence and dependencies

### Durable evidence versus local convenience checkouts

**Durable evidence** of completed work is recorded in Git and published
artifacts—not in long-lived local trees under `.worktrees/`. Prefer, in order:

1. Exact commit SHAs (and ancestry on `main` or another durable ref)
2. Approved release tags or verified archives / Git bundles
3. Dated How/docs evidence records and `docs/evidence/*.json` (or component
   equivalents) that name those SHAs, image digests, and results

Do **not** keep git worktrees, detached clone forests, or build-output-heavy
snapshots under `.worktrees/` merely to prove that work was done. Those paths
are optional **convenience layouts** for an active procedure that needs a frozen
local root (for example `sources.sh` exporting `TASK9_*_REPO`). When the
procedure ends—or when rematerializing from SHAs is enough—remove the local
tree and update the workspace status so readers are not told a retired path is
still current.

### When a local checkout may be retained

Record the repository, owner, exact commit, branch and checkout path where
applicable, dependency, and **retirement condition** for each retained branch,
git worktree, or non-git convenience snapshot. Use the workspace status for
shared inputs and the owning project spec or issue for local exceptions. Use
workspace-relative paths in public records.

Retain a local checkout only while at least one of these is true:

- An active mount, bind, or live acceptance/regression packet still depends on
  that path
- A maintainer-approved procedure still requires rematerializing from that
  layout before the next scheduled run
- A retention exception is recorded with an owner and explicit end condition

Preflight and regression sources pinned to a particular revision may use
detached checkouts **for that active need**. After retirement, rematerialize by
checking out the recorded SHAs rather than preserving multi-gigabyte copies.

### Historical links and branch names

Point links to current guidance at `main`. For historical evidence, record the
exact commit and keep it reachable from a durable ref, an approved release
tag, or a verified archive. Verify a Git bundle and its prerequisites before
relying on it for recovery. A worktree path can be recreated for an old commit
when an active acceptance procedure still needs that path; recreation is not a
reason to leave the path forever.

Former topic or release **branch names** may appear in dated records. After
their tips are on `main` (or another durable ref), prefer SHA pins in new
procedures. Remote branch refs kept only as named pointers are optional and may
remain where repository rulesets block deletion; they are not substitutes for
SHA-based evidence.
[Workspace historical Task 9 pins](../../../docs/workspace-status.md#historical-task-9-release-pins-2026-12-16) · [Git bundle](https://git-scm.com/docs/git-bundle)

## Repository settings and periodic review

- Protect `main` with PRs and prohibit force pushes and deletion. Apply the
  specification-owner review rules in Decision 004. Require the CI checks that
  run reliably for PRs in each repository as coverage becomes available.
- Enable automatic deletion of merged PR branches after protecting any
  retained release branches from deletion. A maintainer can retire a
  protected branch after confirming its recorded retirement condition.
- Keep periodic hygiene audits read-only. Report branch tip, proposed
  disposition and reason, outstanding work or dependencies, and current
  retention records. Branch age can prompt a review. Confirm ancestry,
  merge evidence and dependencies before any deletion.
- In the same audit, list ignored `.worktrees/` entries (git worktrees and
  non-git snapshots). For each entry, classify **active procedure input** versus
  **convenience / historical ballast**. Propose retirement when durable SHA or
  evidence records already cover the work and no active packet depends on the
  path.

[GitHub rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) · [Automatic branch deletion](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-the-automatic-deletion-of-branches)
