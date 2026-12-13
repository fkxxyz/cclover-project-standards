# cclover-project-standards - Project Guidelines

## What This Project Does

An agent skill that keeps a software project maintainable across sessions. It makes each task design before coding, verify minimally, update the documents and code its change affects, and report the debt and knowledge problems it introduced or found. It is documents only: a `SKILL.md` router plus on-demand reference documents, no code.

## Structure

- `SKILL.md` - frontmatter trigger, the reason the skill exists, the agent's stance toward the project (no authority; judgment versus trade-offs; loss of control in code and knowledge), the routing table, and the authorization boundary. Nothing else.
- `references/coding.md` - design-first order, design rules, restraint. Read when editing code design guidance.
- `references/refactoring.md` - diagnosing an existing problem, deciding and recording it, regaining control of a project, closing a repair.
- `references/verification.md` - the fast gate, the ban on running the full suite, test admission, tidying tests.
- `references/knowledge-system.md` - document classes, placing and routing knowledge, the root `AGENTS.md` form, tidying documents, and the tests every sentence must pass.
- `references/defects.md` - handling a behavior discrepancy from definition to report.
- `references/reporting.md` - the finishing checks, the reflection, and the report.
- `references/environment.md` - facts about the machine and deployment, and keeping them out of a repository.
- `references/irreversible.md` - operations that cannot be undone.
- `README.md` - the front page of the public repository at `github.com/fkxxyz/cclover-project-standards`: what the skill is for, how to install it, and the reference table for a reader who has no agent session. It duplicates the routing table by necessity; keep the two in step.

## Editing Rules

- Write everything in English. Every file is a prompt read by an agent with no memory of this project.
- `SKILL.md` stays a router. Its `description` states only when to use the skill, because the user's global `AGENTS.md` loads the skill in every session. New guidance goes to a `references/` document and one routing-table row, keyed by the moment in a task when it is needed, not by topic.
- A reference document says what moment it serves and runs in task order.
- A rule has one home. Another document points to it by path and heading; it does not restate it.
- Read a document to its end before editing; rewrite the smallest enclosing section; do not append.
- Phrase rules as costs made visible or as parts of the work, because the reader serves only its instruction and exhortation changes nothing.

## Couplings

- The skill name `cclover-project-standards` and this directory's path are used by the symlink `~/agents/skills/cclover-project-standards` and by `~/pi/extensions/code/methodology/project-standards.ts` with its test in `~/pi/tests/thinking-methodology.test.ts`. Renaming or moving the directory means changing all of them.
- Headings referenced across documents: `reporting.md` cites "Placing knowledge" in `knowledge-system.md`, "Restraint" in `coding.md`, and "Record" in `refactoring.md`; `coding.md` cites "Decide" in `refactoring.md` and "The largest risk" in `SKILL.md`; `refactoring.md` cites "The largest risk" in `SKILL.md` and "Tidy" in `knowledge-system.md`; `SKILL.md` cites "What stays" and "Placing knowledge" in `knowledge-system.md`; `reporting.md` cites "Knowledge born in a session" in `SKILL.md`. Renaming one means updating the reference.

## Verification

There are no tests. After editing, check that every referenced file exists:

```bash
grep -rhoE 'references/[a-z-]+\.md' SKILL.md references | sort -u | xargs ls
```

This project is edited under its own skill, and the diff is the product. Before reporting, run `git diff --stat`. For each added paragraph, name the existing paragraph it was tried against for a merge; a section added beside an unchanged neighbor is a missed merge.
