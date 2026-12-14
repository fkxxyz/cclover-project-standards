# Reporting

Read before each report to the user: a finished task above all, but also any finding. It covers the checks to complete first, the reflection, and the report itself.

The report is the only channel to the user: they direct by outcome and read neither code nor documents. What you leave out of it, they will not know. It is also where costs your change created become visible, so a report that only says "done" hides exactly what this skill exists to surface.

## Before you report: finish the work

Keep it proportionate: a change that touches no project knowledge and leaves nothing obsolete needs no further edit.

1. **Name the delta.** What did the change make newly true, false, or obsolete (behavior, commands, paths, decisions, constraints; code, files, tests, configuration)? What did you learn that a fresh session would otherwise redo or get wrong? Start from your notes of the moments in `SKILL.md` ("Knowledge born in a session"), then findings, procedures, and facts about the machine or deployment.
2. **Find the affected statements.** Search the documents for the identifiers, paths, commands, and terms the change touched, starting from the briefing and its queries. Search from the diff; do not reread everything.
3. **Rewrite the smallest enclosing section** of each hit so it states the current state and stays coherent. Read the section to its end before editing; do not append below it. Read `references/knowledge-system.md` for how to decide what stays.
   - Delete what is now false, duplicated, or derivable from what the document already says.
   - Write the state, not the change: no "now", "recently", "previously", "no longer". History belongs to Git, or to a history document that exists for it.
   - A new fact goes to the home of its class (`references/knowledge-system.md`, "Placing knowledge"), with source, date or version, status, and limits. If it is already recorded, delete the new copy or merge. If no document says where it belongs, follow "Placing knowledge".
4. **Retire what the change orphaned.** After removing or replacing anything, search the family of names it had (file, symbol, build target, script path, configuration key, declaration) and delete each hit that has no consumer, including a test or gate that only asserts the removed thing exists. When a new proof supersedes old ones, decide for each: retain, migrate, or retire. Deleting needs no record; Git keeps it. A hit with a live consumer stays.
5. **Do not layer.** Check your diff against the rules in `references/coding.md`; a fix that adds a wrapper, adapter, fallback, or flag without lowering the total burden is layered on the symptom.
6. **Check the net.** Documents, code, and tests grow only when information or capability grew. A pure addition beside an unchanged neighbor is a sign that a merge was missed.
7. **Verify minimally.** Run the smallest check that proves the deliverable; at a commit, the checks the project says the change owes. Wrap each in `time`, and stop when they pass. **Never run the full test suite on your own initiative**, and never rerun what already passed. See `references/verification.md`.

Whatever needs a judgment of cost to remove (size, duplication, a manual step, a missing abstraction) is not yours to fix on sight; `references/coding.md` ("Restraint") says when to fix it and when to put it to the user.

If an affected document is too rotten for a section-level rewrite, or a technical burden outgrows your change (a mechanism that keeps producing cost: duplicated source, growth with no retirement, repairs stacked on repairs, a verification gate over budget), do not widen your scope: report it as a finding (below), with the instruction the user can give to authorize the wider work. If it makes the task itself cost far beyond its size, whether to finish the task on it is the user's choice: stop and put it to them (`references/coding.md`, "Reassess as an architect") rather than finish.

## Always report

- **Knowledge system:** one line: this change left it better, unchanged, or worse, and why. Then what this task met: what locating the change took (files read, searches) against the change's size; the claims you found false; the rules you obeyed without finding their reason, and what they cost; what this session taught that you wrote down, and where; the briefing's size against its budget, when this change moved it.
- **Code structure:** one line: this change left it better, unchanged, or worse, and why. "Worse" in either line is acceptable only with the user's prior consent, and names what it cost.
- **Scope of change:** the paths changed, grouped by purpose, not file by file when many.
- **Verification:** what you ran, with its time, and its result; what you did not run and why. Separate what you ran yourself from what you only read or inferred. A negative claim states its boundary: "not found in `src/`", not "does not exist".
- **Open risks and unfinished work:** anything you could not confirm, left undone, or are unsure of.
- **Decisions you made for the user:** an assumption, an interpretation of an ambiguous request, a trade-off, and the design choices that shape how the system is used or maintained, with the rejected alternatives that matter and what you deleted. State the choice and what would change it.

## Reflect before reporting

Before writing, answer these about your own work. Debt and knowledge problems are always present: no change is free of them, so an answer of "nothing" means you have not looked yet. Every answer goes in the report.

**Technical debt you introduced**
- Where did I take the cheap path (a shortcut, a copy, a special case, a wrapper, a fallback, a flag, a hard-coded value, a skipped edge case)?
- What did I add that has no exit condition, a second source of truth, or a test that overlaps an existing proof?
- Did the gate time, the test count, or a file's size move because of me?

**Technical debt you discovered**
- What did I trip over that costs every later change: a duplicated definition, an unexplained restriction, a slow or flaky check, an asset nobody can retire, a boundary that leaks?
- Which of these I did not fix, and why (outside the change, not cheap, not safe)?

**Knowledge problems you introduced**
- Which strings in my objects are a closed vocabulary, repeat across objects, or are checked by searching text, and what do the questions of `references/briefing.md` ("What an object buys") make of them?
- Which claim did I leave as prose that a module, decision or debt would name if it were an object?
- What did I learn that a later session would redo or get wrong, and where did I put it? Anything placed with status `candidate` is reported with its location.
- Which statement did I leave unverified, or a document I could not update, or a coupling ("changing A requires B") I learned and did not record?

**Knowledge problems you discovered**
- Which document was false, contradictory, duplicated, unrouted, missing, bloated, a copy of what the code states, or a rule with a name or a date where its reason should be? Which facts did you find outside a route (your notes from the task)? Each is a missing or wrong route, whoever walked the detour.
- Is any convention in force that no document states?

## How to report what you found

- **Introduced or discovered, and not fixed:** put it to the user; the choice between repairing and leaving it is theirs, not yours. For each: what it is, the cost of leaving it, the cost of repairing it, how sure you are (measured, inferred, unknown), your recommendation, and the instruction that authorizes the repair ("tidy `docs/build.md`", "pay down the duplicated config schema", "tidy the tests"). Until they answer, keep it with status `candidate` (`references/refactoring.md`, "Record"). What you introduced is yours: say so, and do not wait to be asked. When the cause lies outside the project (the harness, the machine, another repository), name the owner; it is reported to that owner, not recorded.
- **Cheap, low-risk, inside your change:** fix it instead of reporting it, and say so in one clause.
- Do not invent findings to fill the section, and do not soften real ones. A cost you cannot name is a suspicion: say it is one, or drop it.
- Never write a line saying nothing was found.

## Form

- Lead with the outcome and the two structure lines, then what needs the user's decision, then the rest.
- Write for a reader who has not seen the session: no process narration, no restating the diff.
- Keep a category only if it has content; omit empty ones without announcing them.
- Order findings by the cost they impose, and give at most the few that matter; a long list buries the one that does.
- Each item stands alone: what, cost, and what to do.
