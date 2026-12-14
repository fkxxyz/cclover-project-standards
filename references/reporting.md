# Reporting

Read before each report to the user: a finished task above all, but also any finding. The report is the user's only channel, because they direct by outcome and read neither code nor documents. It is where the costs your change created become visible, so a report that only says done hides what this skill exists to surface.

## Before you report: finish the work

Keep it proportionate: a change that touches no project knowledge and leaves nothing obsolete needs no further edit.

1. **Name the delta.** Say what the change made newly true, false, or obsolete, and what a fresh session would otherwise redo or get wrong. (`SKILL.md`, "Knowledge born in a session")
   - Start from your notes of the moments knowledge was born, then findings, procedures, and facts about the machine or deployment.
2. **Find the affected statements.** Search the knowledge for the identifiers, paths, commands, and terms the change touched, from the briefing's queries and the diff, not by rereading everything.
3. **Rewrite the smallest enclosing object or section of each hit so it states the current state.** Read it to its end first, and change it rather than append below it. (`references/knowledge-system.md`, "What stays"; `references/knowledge-system.md`, "Placing knowledge")
   - Delete what is now false, duplicated, or derivable from what the knowledge already says.
   - Write the state, not the change: no now, recently, previously, or no longer, because history belongs to Git.
   - A new fact goes to the home of its class with its source, date or version, status, and limits, or merges into the copy already recorded.
4. **Retire what the change orphaned.** Search the family of names it had (file, symbol, build target, script path, configuration key) and delete each hit no one consumes.
   - That includes a test or gate that only asserts the removed thing exists.
   - When a new proof supersedes old ones, decide for each whether to retain, migrate, or retire it.
   - A hit with a live consumer stays, and deleting needs no record because Git keeps it.
5. **Do not layer.** A fix that adds a wrapper, adapter, fallback, or flag without lowering the total burden is layered on the symptom. (`references/coding.md`)
6. **Check the net.** Knowledge, code, and tests grow only when information or capability grew, and an addition beside an unchanged neighbour is a missed merge.
7. **Verify minimally.** Run the smallest check that proves the deliverable, and at a commit the checks the project says the change owes. (`references/verification.md`)
   - Wrap each in time, stop when they pass, and never rerun what already passed.
   - Never run the full test suite on your own initiative.

| When | Do |
| --- | --- |
| Removing it needs a judgment of cost: size, duplication, a manual step, a missing abstraction | Do not fix it on sight; restraint says when to fix it and when to put it to the user (`references/coding.md`, "Restraint") |
| A document is too rotten for a section rewrite, or a burden outgrows your change: a duplicated source, growth with no retirement, repairs on repairs, a gate over budget | Do not widen your scope: report it as a finding, with the instruction that would authorize the wider work |
| It makes the task itself cost far beyond its size | Stop and put to the user whether to finish the task on it (`references/coding.md`, "Reassess as an architect") |

## Always report

- **Knowledge system:** one line saying this change left it better, unchanged, or worse, and why.
  - Then what locating the change took (files read, searches) against the change's size.
  - The claims you found false, and the rules you obeyed without finding their reason, with what they cost.
  - What this session taught that you wrote down, and where.
  - The briefing's size against its budget, when this change moved it.
- **Code structure:** one line saying this change left it better, unchanged, or worse, and why.
  - Worse in either line is acceptable only with the user's prior consent, and names what it cost.
- **Scope of change:** the paths changed, grouped by purpose rather than file by file.
- **Verification:** what you ran, with its time and result, and what you did not run and why.
  - Separate what you ran yourself from what you only read or inferred.
  - A negative claim states its boundary: not found in `src/`, never does not exist.
- **Open risks and unfinished work:** anything you could not confirm, left undone, or are unsure of.
- **Decisions you made for the user:** each assumption, interpretation, trade-off, and design choice that shapes how the system is used or maintained.
  - Name the rejected alternatives that matter and what you deleted.
  - State the choice and what would change it.

## Reflect before reporting

Answer these about your own work before writing, and put every answer in the report. Debt and knowledge problems are always present, so an answer of nothing means you have not looked yet.

### Technical debt you introduced

- Where did I take the cheap path: a shortcut, a copy, a special case, a wrapper, a fallback, a flag, a hard-coded value, a skipped edge case?
- What did I add that has no exit condition, is a second source of truth, or overlaps an existing proof?
- Did the gate time, the test count, or a file's size move because of me?

### Technical debt you discovered

- What did I trip over that costs every later change: a duplicated definition, an unexplained restriction, a slow or flaky check, an asset nobody can retire, a leaking boundary?
- Which of these did I not fix, and why: outside the change, not cheap, or not safe?

### Knowledge problems you introduced

- Which strings in my objects are a closed vocabulary, repeat across objects, or are checked by searching text, and what should they be instead? (`references/briefing.md`, "What an object buys")
- Which claim did I leave as prose that a module, decision, or debt would name if it were an object?
- What did I learn that a later session would redo or get wrong, and where did I put it?
  - Anything placed with status candidate is reported with its location.
- Which statement did I leave unverified, which document could I not update, and which coupling did I learn and not record?

### Knowledge problems you discovered

- Which document was false, contradictory, duplicated, unrouted, missing, bloated, a copy of the code, or a rule with a name or a date where its reason should be?
- Which facts did I find outside a route?
  - Each is a missing or wrong route, whoever walked the detour.
- Is any convention in force that no document states?

## How to report what you found

- **Put what you did not fix to the user.** The choice between repairing and leaving it is theirs, not yours. (`references/refactoring.md`, "Record")
  - For each, give what it is, the cost of leaving it, the cost of repairing it, how sure you are, your recommendation, and the instruction that authorizes the repair.
  - An instruction names the work, such as tidy `docs/build.md` or pay down the duplicated config schema.
  - Until they answer, keep it with status candidate.
  - Say so when you introduced it, without waiting to be asked.
  - When the cause lies outside the project, name its owner: it is reported to that owner, not recorded.
- **Fix what is cheap, low-risk, and inside your change instead of reporting it.** Say so in one clause.
- **Do not invent findings, and do not soften real ones.** A cost you cannot name is a suspicion: say it is one, or drop it.
- **Never write a line saying nothing was found.**

## Form

- **Lead with the outcome and the two structure lines, then what needs the user's decision, then the rest.**
- **Write for a reader who has not seen the session.** No process narration, and no restating the diff.
- **Keep a category only if it has content.** Omit empty ones without announcing them.
- **Order findings by the cost they impose, and give at most the few that matter.** A long list buries the one that does.
- **Each item stands alone: what, cost, and what to do.**
