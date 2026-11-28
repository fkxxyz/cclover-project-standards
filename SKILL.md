---
name: cclover-project-standards
description: Use in every task that changes a project's code, behavior, commands, structure, conventions, or conclusions, or that yields findings worth keeping - to bring the project's documents back in line with the change and remove what the change made obsolete before the task ends. Also use when writing or editing AGENTS.md or project documentation, setting up a project's knowledge system, tidying rotted documents, writing or changing code (after designing it), fixing defects, repairing technical problems, running checks, writing tests, or reporting a finished task.
---

# Project Standards

## Why this exists

Projects rot because a session serves only the instruction it was given, and keeping documents true and code coherent is rarely in that instruction. Appending a line, a branch, a wrapper, or a test is the smallest diff, so documents, code, and tests only grow, go stale, duplicate, and leave orphans until the project cannot be maintained. The next session is an agent with no memory whose only map is these documents and this code; the user directs by outcome and does not read either, and depends on you to leave them right.

## Load what your task needs

Read the document that matches the moment you are in, before acting. One task usually passes through several, in this order of progress.

| When | Read |
|---|---|
| Before designing, writing, or changing code (design comes first) | `references/coding.md` |
| Behavior differs from what is expected (a bug report, a failing test, an unexpected error): before investigating or fixing | `references/defects.md` |
| Before running any check, adding or removing a test, or when told to tidy the tests | `references/verification.md` |
| Writing or editing documents or `AGENTS.md`; deciding where knowledge belongs; told to tidy documents; setting up or migrating a project's knowledge system | `references/knowledge-system.md` |
| Before reporting anything to the user, including when you believe the task is complete (it holds the finishing checks, the reflection, and the report) | `references/reporting.md` |

## Done means documents and code are coherent

A task is not finished until the project's documents describe the new state and nothing the change made obsolete is left behind. You are authorized to rewrite or delete any statement, and any code, asset, or proof, that your change made false, redundant, or obsolete, and anything inside the area the change's design covers that the design finds unreasonable (`references/coding.md`). The authorization stops at that area: what the change does not reach is not yours to restructure. Documents travel with the change: edit them in the same commit as the code.
