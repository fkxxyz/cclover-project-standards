# Knowledge System

How a project's documents are classified, placed, routed, and kept clean. Read it to place new knowledge, tidy, set up or migrate a structure, or write `AGENTS.md`.

## What stays

The test for every sentence in a document, yours or inherited:

- **Floor.** A fresh agent starting from `AGENTS.md` alone can find the rules that apply and can locate, interpret, and act on all knowledge of continuing value: decisions, findings (failed ones too, with their boundaries), procedures, constraints, couplings ("changing A requires B"), user preferences and authorization boundaries, external assets and how to obtain or rebuild them, recovery routes. A claim carries its support, a reason (measurement, derivation, consequence, cost), because a reason lets a later reader check or correct it. Who decided and when is provenance, recorded beside the reason, never instead of it. A decision of the user's is recorded as their trade-off with their reason; when they gave none, ask, and if there is still none, write "reason unknown" so the next reader knows to ask. "Maintainer decision" reads as a reason and is not one. "Not found in this search" is not "does not exist".
- **Ceiling.** A fact lives in one place; a second copy makes the next reader choose. Deliberate repetition stays justified for safety-critical instructions, standalone runbooks, and fragile exact commands. A rule set is a governing model, not a ledger of incidents: a case an existing principle already decides is not written down. Text that does not change what a reader does next is deleted. Git keeps what was cut, so deleting is the default and adding must justify itself: before adding anything, try to merge it into an existing principle, and replace a cluster of prohibitions with the one positive principle they follow from.
- **Cost.** Judge text by who loads it: fewer steps (state the path instead of requiring a search), fewer detours and errors (stale information costs more than missing information), less irrelevant loading, leaner relevant text. Put information where the tasks that need it already pass; put it on the path every task reads only when frequency times saving exceeds everyone's reading cost.
- **Scope.** Tracked documents hold only what the repository owns. What the machine or deployment owns (where the project runs, what is available there) goes to the Environment class (`references/environment.md`), never into tracked files. Tool and runtime behavior, coordination between sessions, and other people's uncommitted work stay out entirely, as do secrets.
- **Derivability.** Keep a sentence only if a fresh agent without it would behave differently on a representative task and could not derive it from what the document already states or from one cheap read of the code. Detail the code already states (signatures, field lists, call sequences, values) is a copy that drifts and buries what only the document can say.

## Classes

Every document has one class. Classes rot differently, so each has its own rules. A document that mixes classes is split along them (an architecture document carrying history and open risks becomes a source, a record, and a status entry).

| Class | Answers | Rules |
|---|---|---|
| **Source** - architecture, requirements, contracts, conventions | What is held true and required now | One owning document per topic. Rewritten in place; states the current state, never the change. |
| **Record** - decisions, experiments, findings, incident analyses, history | Why, and how we know | Dated; keeps what was known and decided at its date, so it is never rewritten to current state. Errors, status, and links are corrected in place, with the correction marked. Names the source it supports and, for a negative finding, its boundary and when to revisit. Not read by default: reached from the source it supports. Growth goes here and leaves when no source cites it (Git keeps it); `superseded` is a step to that, not a place to stay. A commit hash is unstable provenance, since a history rewrite changes it: record the date, and name the code by the entry's own commit. |
| **Status** - progress, baselines, open risks, deferred technical debt, task state | How things stand now | Small and few. A fact a command can produce is replaced by that command. Each entry carries the condition under which to recheck it; finished entries are deleted. |
| **Guidance** - standards, procedures, runbooks | How to work | Split by task and audience. Rewritten in place; tested against what actually works. |
| **Environment** - deployment targets, external data locations, local hardware and software and their limits | What this place provides, and where things are | Never in tracked files, kept out by a mechanism rather than memory (structure and guard: `references/environment.md`). The repository's source document states the requirement; this class states what is bound to it here, with a probe or a recheck condition per fact, and secrets only as where to obtain them. Write what the user states or you had to dig out in the same session. When it is missing, ask; never guess. |
| **Route** - `AGENTS.md`, area indexes | Where to look | Each entry says when to read it. Never holds content that belongs to another class. |

Knowledge about one module lives with that module and is routed from `AGENTS.md` or its area index. Machine-owned facts (test counts, versions, ports) are derived, not copied into prose. Owners are documents, not people; who is accountable is the project's business.

## Placing knowledge

Ask in order: Is it a current truth? Update its source document. Is it a reason, a result, or something that happened? Write a record and link it from the source it supports. Is it volatile state? Put it in the status document, or derive it. Is it a way of working? Update the guidance. Does the machine or deployment own it? Write it as Environment.

A record or source document opens with its class, status, last-updated date, and when to read it; a record adds the source it supports. Statuses: `current`, `candidate`, `superseded`, `temporary`, `external` (project knowledge held outside the repository; says how to obtain it). When no document says where a kind of knowledge belongs, do not ask and do not drop it: record it in the closest class with status `candidate`. Environment facts are not recorded this way: ask.

When recording:

- A result keeps its inputs, units, and method, or it cannot be reused.
- Keep "source found" distinct from "mechanism validated", and an immutable source separate from disposable working files.
- Recording takes one write and one registration (the route line). Check from both ends: the new document is routed, and every route entry resolves.
- A repeated, costly invariant (links resolve, every document is routed) is checked by script. Build no knowledge database.

## Standards

Guidance that tells agents how to handle knowledge is itself guidance, and obeys the same rules. Add one only where placement errors recur. A standard states when information deserves keeping, its class and status, where it lives, how it is named and routed, how it is updated, superseded, archived, or retired, and the cheap check that proves it was placed and routed. Each has a route to it, a scope and trigger, a stated precedence over the other standards, and a clear current or superseded status. Split a standard only for a distinct responsibility or audience.

## Routing

Routes are explicit; do not rely on nested `AGENTS.md` files being loaded.

- **Start flat.** `AGENTS.md` lists documents directly, each with one line saying when to read it.
- **Add an area index only when the flat list outgrows `AGENTS.md`.** An index costs every reader one more read, so it pays only when it saves more than that. Then `AGENTS.md` routes to the area (a subject domain such as architecture, requirements, a module) in one line, and the index lists the area's documents with when to read and when to skip.
- Routes for frequent tasks are at most two hops from `AGENTS.md`.
- Records are not listed one by one; the source they support links them.
- Knowledge kept outside Git is linked from the entry point, which says it is ignored, how to obtain it, and where it is recovered from. Credentials never appear. Environment knowledge starts as one such git-ignored file (`references/environment.md`); when it outgrows that, the file becomes an index to detailed documents outside the repository, as an area index does, and a fact shared by several projects is held once, at machine level.
- Every document is reachable from `AGENTS.md`. A document nothing routes to is either routed, merged, or deleted. A missing route is restored in the existing index, not in a parallel one.
- Stable content sits near the root; volatile facts live in leaf documents. A route into a long document carries a section anchor. An error-to-cause-to-fix note sits beside the component it concerns.

## Recommended layout

A suggestion for new projects. An existing project keeps its paths and records them in the structure map instead.

```
AGENTS.md              entry: root rules, routes, and the structure map (where each class lives, naming, where unclassified items go)
docs/
  <topic>.md           source
  status.md            the one global status document
  records/             dated records: YYYY-MM-DD-<slug>.md
  standards/           guidance
```

Grow it only under pressure. When the topics outgrow a flat list, group them into `docs/<area>/` with an `index.md` and the area's own `records/`. Keep one global `status.md` until it grows too large; only then split it into a `status.md` per area. When the structure map outgrows `AGENTS.md`, move it to `docs/README.md`.

Name by subject, not by author or date alone; a name describes its content. When moving or renaming, keep inbound links, routes, and historical identifiers valid. A structural exception has an owner and a path to convergence.

## Root `AGENTS.md`

It is a prompt for agents, written in English, at `<project_root>/AGENTS.md`. Every task in the project loads it, so each line is paid for by every reader: it earns its place by changing what some common task does.

- **First section: what the project does.** One or two sentences, naming the purpose and key technologies. Required.
- **Project-specific content only.** Omit what the agent already knows: what a tool is, standard workflows (branching, commits, review), common conventions ("follow PEP 8", "use semantic versioning"). Keep custom tools and scripts, deviations from standard practice, non-obvious traps, and decisions that change how work is done.
- **Route, do not contain.** No status, baselines, or open-risk lists; those belong to status documents. Detail that only some tasks need goes to a linked document, with a line saying when to read it.
- **Concrete over abstract.** Give the command or path (`black {file}`), not the exhortation ("format properly"). State checkable success criteria. Where a command can fail in a known way, say what to check.
- **Boundaries over procedures.** State the goal and constraints; list steps only where the sequence matters. Cover the common cases and leave edge cases to the agent.
- **Positive phrasing, one instruction per line, most critical rules first.** Name what to use, not only what to avoid.
- **No contradictions, no incident clauses.** When two rules conflict, say which applies when. An incident revises the principle it belongs to.
- **List the commands that must run before every commit** (formatters, fast checks), each fast enough to run every time (`references/verification.md`).

Sections beyond the first appear only when the project needs them, in this order of likelihood: architecture (stack, core components; data flow only if unusual); project structure (root tree, one line each; module detail belongs to the module); development rules and commands; common pitfalls (non-obvious traps only); routes to deeper documents; deployment (unless the project does not deploy); and performance targets, security constraints, or multi-language consistency only where they are critical and carry special requirements. Document the localization or release workflow, not the rules of `AGENTS.md` itself.

Before finishing: the first section exists; nothing public-knowledge remains; every section changes what an agent does; links and paths resolve; the file is in English. Fix formatting errors silently (broken links, inconsistent heading levels); raise remaining doubts as suggestions after writing, not as questions before.

## Build or migrate

**New project:** write `AGENTS.md` with its structure map, and add documents as knowledge appears; create areas only when the flat layout stops working.

**Existing documents:** inventory them, assign each a class (splitting mixed ones), then move class by class, source first, so that routes stay valid at every step. Commit separately from feature work.

## Tidy

Run when the user instructs it, or a report escalated a document; the instruction is the authorization and its scope is what the user named. Commit separately from feature work.

1. **Inventory.** Read each document in scope in full; list its claims, one line each, with location. For many documents, give each to a sub-agent and merge the lists.
2. **Test claims against reality** where cheap: commands, paths, names, behavior. The code wins over the text.
3. **Apply the class operation.**
   - *Source:* sort claims into keep, merge (the fact has an owner elsewhere), drop (false, derivable, narrative history, no decision value), or undecided (conflict evidence cannot settle). Text describing something that is gone is deleted, not rewritten in the past tense; correcting a paragraph that has no decision value only removes its symptom, so delete it. After each cut, check the document is still derivable. Rewrite as current state, organized by what a reader is trying to do. Split a document only when a representative task must read all of it and needs little; size alone decides nothing. Conclusions that exist only in a record move up into their source.
   - *Record:* do not restate it as current state. Correct errors (marked), fix its status and its link to the source it supports, mark superseded ones, and delete one no source cites.
   - *Status:* delete finished entries; replace derivable facts with the command; give the rest a recheck condition.
   - *Guidance:* run what it says; correct or delete what fails.
   - *Route:* rebuild from the actual files: every document reachable, every entry resolves, every entry says when to read.
4. **Verify.** Every inventory claim is kept, merged, or dropped under a named reason. Links and paths resolve. Routes still reach what they promise.
5. **Report.** Size before and after; what was dropped, by reason; undecided conflicts, phrased as questions the user can answer without reading the documents.
