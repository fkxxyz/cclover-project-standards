# cclover-project-standards

An agent skill that keeps a software project maintainable across sessions.

## Why

An agent session serves only the instruction it was given. Keeping a project's documents true and its code coherent is
rarely part of that instruction, so documents, code, and tests only grow, go stale, duplicate, and leave orphans. The
next session arrives with no memory, and its only map is what the previous one left behind.

This skill makes each session design before coding, verify minimally, update the documents and code its change affects,
and report the debt and knowledge problems it introduced or found. It treats the agent as the project's owner rather
than a contractor: a flaw it has seen is its own to report or repair, and the largest risk is not a bug but losing
control of the code and of the knowledge that describes it.

## Install

The skill is a directory of Markdown files. Any agent that discovers skills as `<skills-dir>/<name>/SKILL.md` can use
it:

```bash
git clone https://github.com/fkxxyz/cclover-project-standards
ln -s "$PWD/cclover-project-standards" ~/.agents/skills/cclover-project-standards
```

A session then loads it whenever a task touches a project. Its trigger is deliberately broad: reading, searching, and
answering a question about a project count, because a false understanding formed early is what the skill exists to
prevent.

## Contents

`SKILL.md` is a router: the reason the skill exists, the agent's stance toward the project, and a table mapping each
moment in a task to the reference document that answers it. The references are read on demand, so a session pays only
for the guidance its current step needs.

| File | Moment |
|---|---|
| `references/briefing.md` | writing knowledge objects; building or repairing the one command that tells every session what it must know |
| `references/coding.md` | designing or changing code |
| `references/refactoring.md` | instructed to repair, refactor, or regain control |
| `references/defects.md` | behavior differs from expectation |
| `references/verification.md` | running a check or changing a test |
| `references/knowledge-system.md` | writing documents, deciding where knowledge belongs |
| `references/objectifying.md` | turning a document into knowledge objects |
| `references/environment.md` | a fact about the machine or deployment |
| `references/irreversible.md` | an operation that cannot be undone |
| `references/reporting.md` | before each report to the user |

## What it is not

It is not a style guide, a linter, or a checklist. Its only code is the briefing tool in `meta/` that a project copies. Its rules are written as costs made visible,
because an agent follows the instruction it was given and exhortation changes nothing.
