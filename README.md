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

A project's own `guide <name>` command finds these guides under `~/.agents/skills` or `~/.claude/skills`, or where `CCLOVER_STANDARDS` points. A session then loads it whenever a task touches a project. Its trigger is deliberately broad: reading, searching, and answering a question about a project count, because a false understanding formed early is what the skill exists to prevent.

## Contents

`SKILL.md` is a router: the reason the skill exists, the agent's stance toward the project, and a table mapping each moment in a task to the guidance that answers it. A guide is written for agents and kept as objects, not as a file: `python3 -m knowledge guide <name>` in the skill's directory prints it. Each guide is read only at its moment, so a session pays only for what its current step needs.

| When | Read |
| --- | --- |
| Something is wrong, or the user says or asks whether it is: an error, a failing test, a rule not kept, a result, document or answer they object to. | `guide defects` |
| The user says what a product should be or corrects the agent's picture of it, or the agent is about to record a requirement. | `guide requirements` |
| An agent is about to design or change anything, or to suggest how, even when only investigating. | `guide coding` |
| A small change needs much reading, a briefing is wrong, a rule has no reason, or the user orders a repair, refactor or problem hunt. | `guide refactoring` |
| Something an agent reads is over its length limit, or stays under it only by being folded, numbered or cut in parts. | `guide over_limit` |
| An agent is about to run a check, add or remove a test, or tidy the tests. | `guide verification` |
| An agent writes or changes knowledge objects or documents. | `guide objects`, `guide recording` |
| The user gives a reason, an attempt fails, or a fact no document states turns up. | `guide recording` |
| An agent sets up a knowledge package, defines a custom class, rule, or relation, or writes a guide or rendered page. | `guide schema` |
| The user orders a project's knowledge built or migrated. | `guide objectifying` |
| A task needs or states a fact about the machine or the deployment: a host, path, address, domain, or what is installed, stored or running there. | `guide environment` |
| An agent is about to run an operation that cannot be undone: rewriting history, force-pushing, deleting or migrating data, or changing a production system. | `guide irreversible` |
| An agent is about to reply with a work or investigation result. | `guide reporting` |
| An agent is about to commit or push. | `guide reporting` |

`meta/` holds the briefing tool every project copies, and `knowledge/` this project's own knowledge, its guides included.

## What it is not

It is not a style guide, a linter, or a checklist. Its rules are written as costs made visible, because an agent follows the instruction it was given and exhortation changes nothing.
