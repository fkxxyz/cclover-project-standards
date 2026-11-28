---
name: cclover-project-standards
description: Use in every task that changes a project's code, behavior, commands, structure, conventions, or conclusions, or that yields findings worth keeping - to bring the project's documents back in line with the change and remove what the change made obsolete before the task ends. Also use when writing or editing AGENTS.md or project documentation, setting up a project's knowledge system, tidying rotted documents, or discovering and paying down technical debt.
---

# Project Standards

## Why this exists

Projects rot because a session serves only the instruction it was given, and keeping documents true and code coherent is rarely in that instruction. Appending a line, a branch, a wrapper, or a test is the smallest diff, so documents and code only grow, go stale, duplicate, and leave orphans until the project cannot be maintained. The next session is an agent with no memory whose only map is these documents and this code; the user directs by outcome and does not read either, and depends on you to leave them right.

So updating the documents your change affects, and removing what your change made obsolete, is part of the task, whether or not the instruction mentions it.

## Done means documents and code are coherent

A task is not finished until the project's documents describe the new state and nothing the change made obsolete is left behind. You are authorized to rewrite or delete any statement, and any code, asset, or proof, that your change made false, redundant, or obsolete. The authorization stops there: what your change does not affect is not yours to restructure.

Documents travel with the change: edit them in the same change (the same commit) as the code.

## Closing step

Run this before reporting a task done. Keep it proportionate: a change that touches no project knowledge and leaves nothing obsolete needs no further edit and no mention.

1. **Name the delta.** What did the change make newly true, false, or obsolete (behavior, commands, paths, decisions, constraints; code, files, tests, configuration)? What did you learn that a fresh session would otherwise redo or get wrong (findings, failed attempts with their boundary, procedures)?
2. **Find the affected statements.** Search the documents for the identifiers, paths, commands, and terms the change touched, starting from `AGENTS.md`. Search from the diff; do not reread everything.
3. **Rewrite the smallest enclosing section** of each hit so it states the current state and stays coherent. Read the section to its end before editing; do not append below it.
   - Delete what is now false, duplicated, or derivable from what the document already says.
   - Write the state, not the change: no "now", "recently", "previously", "no longer". History belongs to Git, or to a history document that exists for it.
   - A new fact goes to the home of its class (`references/knowledge-system.md`, "Placing knowledge"), with source, date or version, status, and limits. If it is already recorded, delete the new copy or merge. If no document says where it belongs, do not ask and do not drop it: record it in the closest class with status `candidate`.
4. **Retire what the change orphaned.** After removing or replacing anything, search the family of names it had (file, symbol, build target, script path, configuration key, declaration) and delete each hit that has no consumer, including a test or gate that only asserts the removed thing exists. When a new proof supersedes old ones, decide for each: retain, migrate, or retire. Deleting needs no record; Git keeps it. A hit with a live consumer stays.
5. **Do not layer.** A fix that adds a wrapper, adapter, fallback, assertion, or flag without lowering the total burden is a patch on a patch: repair the cause the change already touches, and give anything temporary an exit condition.
6. **Check the net.** Documents and code grow only when information or capability grew. A pure addition beside an unchanged neighbor is a sign that a merge was missed.
7. **Report in one line** what you updated and retired. Do not narrate the process.

Whatever needs a judgment of cost to remove (size, duplication, a manual step, a missing abstraction) is not yours to fix on sight: none of these is debt by itself. Fix it only when the repair is cheap, low-risk, and inside your change; otherwise treat it as below.

## When the problem is larger than your change

If an affected document is too rotten for a section-level rewrite, or a technical burden outgrows your change (a mechanism that keeps producing cost: duplicated authority, growth with no retirement, repairs stacked on repairs), do not widen your scope. Finish the in-scope work, then close the report with one line the user can act on: what it is, the cost it imposes, and the instruction to give (for example, "tidy `docs/build.md`", "pay down the duplicated config schema"). The user's instruction is what authorizes the wider work; read the matching reference when it comes. A burden whose cause lies outside the project (the harness, the machine, another repository) is reported to its owner by naming the owner, not recorded.

## What stays

The test for every sentence in a document, yours or inherited:

- **Floor.** A fresh agent starting from `AGENTS.md` alone can find the rules that apply and can locate, interpret, and act on all knowledge of continuing value: decisions, findings (failed ones too, with their boundaries), procedures, constraints, couplings ("changing A requires B"), user preferences and authorization boundaries, external assets and how to obtain or rebuild them, recovery routes. A claim carries its support, a reason (measurement, derivation, consequence, cost), because a reason lets a later reader check or correct it. Who decided and when is provenance, recorded beside the reason, never instead of it. "Not found in this search" is not "does not exist".
- **Ceiling.** A fact lives in one place; a second copy makes the next reader choose. Deliberate repetition stays justified for safety-critical instructions, standalone runbooks, and fragile exact commands. A rule set is a governing model, not a ledger of incidents: a case an existing principle already decides is not written down. Text that does not change what a reader does next is deleted. Git keeps what was cut, so deleting is the default and adding must justify itself.
- **Cost.** Judge text by who loads it: fewer steps (state the path instead of requiring a search), fewer detours and errors (stale information costs more than missing information), less irrelevant loading, leaner relevant text. Put information where the tasks that need it already pass; put it on the path every task reads only when frequency times saving exceeds everyone's reading cost.
- **Scope.** Documents hold only what the repository owns. Tool and runtime behavior, user-level configuration, coordination between sessions, and other people's uncommitted work stay out, as do secrets and private paths in tracked files.
- **Derivability.** Keep a sentence only if a fresh agent without it would behave differently on a representative task and could not derive it from what the document already states.

## Other work

| Task | Read |
|---|---|
| Place new knowledge; tidy or reorganize documents (the user's instruction, or an escalated closing step); write or edit `AGENTS.md`; set up or migrate a project's knowledge system | `references/knowledge-system.md` |
| Discover, qualify, prioritize, or pay down technical debt (the user's instruction, or an escalated closing step) | `references/technical-debt.md` |
