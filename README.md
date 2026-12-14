# cclover-project-standards

An agent skill that keeps a software project maintainable across sessions.

## Why

An agent session serves only the instruction it was given. Keeping a project's documents true and its code coherent is rarely part of that instruction, so documents, code, and tests only grow, go stale, duplicate, and leave orphans. The next session arrives with no memory, and its only map is what the previous one left behind. This skill makes each session design before coding, verify minimally, update the knowledge and code its change affects, and report the debt and knowledge problems it introduced or found. It treats the agent as the project's owner rather than a contractor: a flaw it has seen is its own to report or repair. The largest risk is not a bug but losing control of the code and of the knowledge that describes it.

## Install

Any agent that discovers skills as `<skills-dir>/<name>/SKILL.md` can use it, and reading its guides needs Python 3.11 or later:

```bash
git clone https://github.com/fkxxyz/cclover-project-standards
ln -s "$PWD/cclover-project-standards" ~/.agents/skills/cclover-project-standards
```

A session then loads it whenever a task touches a project. Its trigger is deliberately broad: reading, searching, and answering a question about a project count, because a false understanding formed early is what the skill exists to prevent.

## Contents

`SKILL.md` is a router: the reason the skill exists, the agent's stance toward the project, and a table mapping each moment in a task to the guidance that answers it. A guide is written for agents and kept as objects, not as a file: `python3 -m knowledge guide <name>` in the skill's directory prints it. Guidance not yet turned into a guide is a file under `references/`, and either is read only at its moment, so a session pays only for what its current step needs.

| Read | When |
| --- | --- |
| `references/briefing.md` | Before writing or changing a knowledge object (a module, decision, requirement, debt…) or a project's briefing, and when a briefing fails, misleads, or exceeds its budget. |
| `guide objects` | Before writing a knowledge object or class, for how the meta-code names, checks and renders it, and before changing the meta-code itself. |
| `references/coding.md` | Before designing, writing, or changing code, since design comes first. |
| `references/refactoring.md` | When the user instructs a repair, a refactor, or a hunt for problems, or a task stopped because its area is out of control and the user chose to repair it first. |
| `references/defects.md` | When behaviour differs from what is expected (a bug report, a failing test, any error), before investigating or fixing. |
| `references/verification.md` | Before running any check, adding or removing a test, or when told to tidy the tests. |
| `references/knowledge-system.md` | When writing or editing documents, deciding where knowledge belongs, tidying documents, or setting up or migrating a project's knowledge system. |
| `guide objectifying` | Before turning a document into knowledge objects, and before migrating the next one. |
| `references/environment.md` | Before any statement about the machine or deployment (a host, path, address, domain, or what is installed, stored or running there), a script that needs one, or a machine's identity in a repository. |
| `references/irreversible.md` | Before an operation that cannot be undone: rewriting history, force-pushing, deleting or migrating data, changing a production system. |
| `guide reporting` | Before each report to the user, including when you believe the task is complete: it holds the finishing checks, the reflection, and the report. |

`meta/` holds the briefing tool every project copies, and `knowledge/` this project's own knowledge, its guides included.

## What it is not

It is not a style guide, a linter, or a checklist. Its rules are written as costs made visible, because an agent follows the instruction it was given and exhortation changes nothing.
