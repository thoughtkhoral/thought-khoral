# ThoughtKhoral: project overview

> **Documentation draft.** Derived from the draft
> [product vision](../.ai/specs/what/product-vision.md),
> [concept and engagement](concept-and-engagement.md),
> [approved root specifications](../.ai/specs/README.md), and the
> [capability roadmap](roadmap.md). Intended audience and benefits still need
> product-owner and user validation.

## What the project is for

ThoughtKhoral explores a **conference-room** style workspace: **many humans and
many agents** collaborate in the same room to **define goal(s)** and work out
**how to meet them**. Messages capture discussion; agent contributions bring
domain expertise, general reasoning, or skill execution; humans decide what
becomes authoritative room context.

That separation matters when a team must return to a discussion and understand
what was agreed, where an agent result came from, and which information was
visible to whom. It is product intent, not a measured claim of improved
productivity.

Start with the [concept and engagement](concept-and-engagement.md) orientation
if you are here to understand the ambition or contribute ideas.

## Ambition versus today

| Theme | Ambition | Today (local MVP / reference demos) |
| --- | --- | --- |
| Collaboration | Many humans × many agents toward shared goals | Small-room proofs: typically two humans with reference agents |
| Goals | Goals with many decisions; shared decisions; goal dependencies | Human `/decisions` and active collective memory only |
| Agents | Domain experts, general thinkers, standards-based skill runners | Pinned deterministic skills; opt-in Pi/Codex as harness/model references; room v2 Brief/Reference |
| Platform role | Room rules, admission, context—not a large bespoke agent catalog | Reference integrations for demos; open admission deferred |

## What you can explore today

For a scannable checklist of human versus agent tasks and availability labels,
see the [human and agent capability checklist](human-agent-capabilities.md).

The local MVP supports an authenticated room with multiple human participants,
ordered events and replay, mentions with room-wide or targeted delivery, and a
human `/decisions` workflow. Deterministic Action Items and Reference Agent
skills demonstrate bounded participation. Opt-in room v2 adds Brief and
Reference delegation. Separate Pi and Codex profiles demonstrate model/harness
participants in a shared room. The memory engine proves private ingestion and
in-memory provenance only.

These paths do not yet provide a goal graph, open Agent Skills admission, or a
domain-agent roster. See [usage examples](usage-examples.md),
[demo readiness](demo-readiness.md), [architecture](architecture.md), and
[roadmap](roadmap.md).

## How the project is organized

Independently versioned repositories. This repository owns cross-project
specifications, governance, and the [repository map](repository-map.md). The
[compatibility matrix](compatibility-matrix.md) records interface boundaries.
[Workspace status](workspace-status.md) is for operators resuming verification—not
the concept front door.

## How to contribute ideas

Primary path: file a clear issue (feature, defect, documentation, architecture,
or governance) in the owning repository. Maintainers triage; accepted issues
drive specification updates. You do not need to submit code.
[Contribution guide](https://github.com/thoughtkhoral/.github/blob/main/CONTRIBUTING.md)
· [Concept and engagement](concept-and-engagement.md#how-to-engage-primary-path)

## Start exploring

Use the [local platform setup](https://github.com/thoughtkhoral/thought-khoral-platform/blob/main/README.md#start-and-verify)
to run the development stack, then follow [usage examples](usage-examples.md) or
[demo readiness](demo-readiness.md).
