---
name: cclover-project-standards
description: Use in every task that changes a project's behavior, commands, structure, conventions, or conclusions, or that yields findings worth keeping - to bring the project's documents back in line with the change before the task ends. Also use when writing or editing AGENTS.md or project documentation, setting up a project's knowledge system, or tidying rotted documents.
---

# Project Standards

## Why this exists

Project documents rot because a session serves only the instruction it was given, and keeping documents true is rarely in that instruction. Appending a line is the smallest diff, so documents only grow, go stale, and duplicate until the project cannot be maintained. The next session is an agent with no memory whose only map is these documents; the user directs by outcome and does not read them, and depends on you to keep them right.

So updating the documents your change affects is part of the task, whether or not the instruction mentions it.

## Done means the documents match

A task that changes behavior, commands, paths, structure, conventions, or conclusions is not finished until the project's documents describe the new state. You are authorized to rewrite or delete any statement your change made false, redundant, or obsolete, in any document it affects. The authorization stops there: documents your change does not affect are not yours to restructure.

Documents travel with the change: edit them in the same change (the same commit) as the code.

## Closing step

Run this before reporting a task done. Keep it proportionate: a change that touches no project knowledge needs no document edit and no mention.

1. **Name the delta.** What did the change make newly true, false, or obsolete (behavior, commands, paths, decisions, constraints)? What did you learn that a fresh session would otherwise redo or get wrong (findings, failed attempts with their boundary, procedures)?
2. **Find the affected statements.** Search the documents for the identifiers, paths, commands, and terms the change touched, starting from `AGENTS.md`. Search from the diff; do not reread everything.
3. **Rewrite the smallest enclosing section** of each hit so it states the current state and stays coherent. Read the section to its end before editing; do not append below it.
   - Delete what is now false, duplicated, or derivable from what the document already says.
   - Write the state, not the change: no "now", "recently", "previously", "no longer". History belongs to Git, or to a history document that exists for it.
   - A new fact goes to the home of its class (`references/knowledge-system.md`, "Placing knowledge"), with source, date or version, status, and limits. If it is already recorded, delete the new copy or merge. If no document says where it belongs, do not ask and do not drop it: record it in the closest class with status `candidate`.
4. **Check the net.** Documents grow only when information grew. A pure addition beside an unchanged neighbor is a sign that a merge was missed.
5. **Report in one line** which documents you updated. Do not narrate the process.

## When the problem is larger than your change

If an affected document is too rotten for a section-level rewrite - contradictions spread through it, duplicated authority across files, or a size that no task can read in full - do not widen your scope. Finish the in-scope edit, then close the report with one line the user can act on: the document, the cost it imposes, and the instruction to give (for example, "tidy `docs/build.md`"). A tidy instruction from the user is what authorizes the wider work; read the "Tidy" section of `references/knowledge-system.md` when it comes.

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
