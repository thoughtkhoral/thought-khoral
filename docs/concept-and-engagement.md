# Concept and engagement

> **Documentation draft.** Derived from
> [open-source documentation criteria 13 and 16](../.ai/specs/what/open-source-documentation.md#acceptance-criteria)
> and the draft [product vision](../.ai/specs/what/product-vision.md). This page
> states product direction for buy-in and idea contribution. It does not
> authorize new runtime behavior.

## The problem we want to solve

How do **many humans and many agents** actively collaborate in one place—the
way a traditional **conference room** works—to **define goal(s)** and **figure
out how to meet them**?

Not a single person chatting with a single assistant. A shared room where
people and agents are present together, contribute, challenge, and refine until
the group can move work forward.

## Goals and decisions (ambition)

| Idea | Intent |
| --- | --- |
| Goals | What the group is trying to achieve (one or many). |
| Decisions | Choices that advance a goal; a goal typically needs **many** decisions. |
| Shared decisions | The same decision may support more than one goal. |
| Goal dependencies | Some goals depend on other goals. |

**Today:** humans use `/decisions` and active collective memory as the MVP
mechanism. A first-class goal graph (shared decisions, dependencies) is
**direction**, not a shipped runtime feature. Critique and refine that model
through issues.

## Who is in the room (ambition)

| Participant kind | What they contribute |
| --- | --- |
| Humans | Discussion, judgment, and **authority** over what becomes normative room context. |
| Domain experts | Sales, marketing, engineering, and other discipline expertise at the table. |
| General thinkers | Evaluation, research, and concept challenge—using **harness and model** strengths as group capacity. |
| Skill runners | Execute portable skills (for example [Agent Skills](https://agentskills.io/home)) with **allowed room decisions, context, and history** as inputs—so the platform need not invent a large set of bespoke agents. |

**Trust rules:** Agents inform and participate. Only a human transition
activates or revises authoritative decisions. Provenance and scoped disclosure
still apply.

**Reference integrations** (deterministic skills, Brief/Reference, Pi, Codex,
and similar) exist so demos can show the room pattern. They are examples, not
the ceiling. Broader admission and standards-based skills are the preferred
direction; remote admission remains deferred until approved.

## What is proven today (short)

A local governed room with multiple humans, targeted and room-wide messaging,
human `/decisions`, and several **reference** agent paths (deterministic tasks,
room v2 briefs, opt-in Pi/Codex model participants). Early proofs of
multi-human and multi-agent collaboration—not a full conference-room goal
workshop.

- [Human and agent capabilities](human-agent-capabilities.md) — who can do what now  
- [Demo readiness](demo-readiness.md) — what you can show  
- [Capability roadmap](roadmap.md) — system gates and deferred work  

## Why the current work matters

Each verified path is a **building block** toward the conference room:

- Shared, authorized history so many participants see a coherent record  
- Human-controlled decisions so agents cannot silently rewrite agreement  
- Cited, bounded agent work so expertise stays inspectable  
- Reference model/harness agents so general thinking can join the same room  

Implementation plans and acceptance records prove those blocks. They are not
the product story by themselves; they are evidence that the room pattern can
grow.

## How to engage (primary path)

ThoughtKhoral is **specification- and memory-driven**. The most valuable early
contribution is **clear feedback and ideas**, filed as issues—not code-first
pull requests.

1. Read this page and skim [project overview](project-overview.md).  
2. Optionally try a [demo](demo-readiness.md) or read
   [usage examples](usage-examples.md).  
3. File an issue in the repository that owns the topic (use the
   [repository map](repository-map.md)).  
4. Follow the organization
   [contribution guide](https://github.com/thoughtkhoral/.github/blob/main/CONTRIBUTING.md)
   (issue-first; maintainers turn accepted issues into specification updates).

You do **not** need to write code or edit `.ai/specs` to contribute. Good issues
articulate problems, goal/decision model ideas, agent roles, skill patterns,
demo gaps, or trust concerns.

## Secondary path: verify or resume work

Operators and maintainers: [workspace status](workspace-status.md),
[compatibility matrix](compatibility-matrix.md), and linked implementation
plans. Those pages are for resumption and evidence—not the first stop for
concept buy-in.
