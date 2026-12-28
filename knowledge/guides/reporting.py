from .._meta import Case, Guide, Point, Question, Section, Step
from .. import guides, skill
from ..requirements.features import engineering, governance
from ..requirements import users
from . import objects, recording

reporting = Guide(
    summary="The finishing checks, the reflection, and the report.",
    when=(users.reporting, users.committing),
    title="Reporting",
    why=(
        users.by_outcome,
        "So the report is the user's only channel.",
        "It is where the costs your change created become visible, so a report that only says done hides what this skill exists to surface.",
    ),
    serves=(
        governance.never_none,
        engineering.own_files,
        engineering.walked,
    ),
)

finish = Section(
    of=reporting,
    summary="Finishing the knowledge the change touched",
    opens="the change made knowledge, a statement or a script obsolete or newly true",
    items=(
        "Keep it proportionate: a change that touches no project knowledge and leaves nothing obsolete needs no further edit.",
        Step(
            "Name the delta.",
            how="Say what the change made newly true, false, or obsolete, and what a fresh session would otherwise redo or get wrong.",
            more=(
                "Start from your notes of the moments knowledge was born, then findings, procedures, and facts about the machine or deployment.",
                "Account for every script created outside the repo or in a temp directory—promoted, proposed if read-only, or confirmed one-off or generic—because an unaccounted script means the task is not finished.",
            ),
            see=lambda: skill.knowledge_born,
        ),
        Step(
            "Find the affected statements.",
            how="Search the knowledge for the identifiers, paths, commands, and terms the change touched, from the briefing's queries and the diff, not by rereading everything.",
        ),
        Step(
            "Rewrite the smallest enclosing object or section of each hit so it states the current state.",
            how="Read it to its end first, and change it rather than append below it.",
            more=(
                "Delete what is now false, duplicated, or derivable from what the knowledge already says.",
                "Write the state, not the change: no now, recently, previously, or no longer, because history belongs to Git.",
                "A new fact goes to the home of its class with its source, date or version, status, and limits, or merges into the copy already recorded.",
            ),
            see=(recording.what_stays, recording.placing),
        ),
        Step(
            "Retire what the change orphaned.",
            how="Search the family of names it had (file, symbol, build target, script path, configuration key) and delete each hit no one consumes.",
            more=(
                "That includes a test or gate that only asserts the removed thing exists.",
                "When a new proof supersedes old ones, decide for each whether to retain, migrate, or retire it.",
                "A hit with a live consumer stays, and deleting needs no record because Git keeps it.",
            ),
        ),
    ),
)

finish_check = Section(
    of=reporting,
    summary="Checking the change before you report",
    items=(
        Step(
            "Do not layer.",
            how="A fix that adds a wrapper, adapter, fallback, or flag without lowering the total burden is layered on the symptom.",
            see=lambda: guides.coding.replace_not_add,
        ),
        Step(
            "Check the net.",
            how="Knowledge, code, and tests grow only when information or capability grew, and an addition beside an unchanged neighbour is a missed merge.",
        ),
        Step(
            "Use what you changed as its user would.",
            how="When the change alters what someone sees or does, finish each story it touches through the real interface, because passing tests show the code does what you meant, not that its user can get their task done.",
            more=(
                "Prefer a fresh sub-agent given only the story and the way in, because you know where everything is and cannot notice what is hard to find.",
                "For an agent's story, give the walker only what the real one starts with, so it has to find the right guide itself, and repair the guide or its route where it stalls.",
                "Walk on a test instance or a dry run, never where a step would move money or change live data.",
                "A story that cannot be finished means the task is not done, and one you could not walk is reported as unverified.",
            ),
            see=lambda: guides.irreversible.irreversible,
        ),
        Step(
            "Verify minimally.",
            how="Run the smallest check that proves the deliverable, and at a commit the checks the project says the change owes.",
            more=(
                "A commit holds only the changes your session made, because another session's unfinished work swept into it ships half-done under your name.",
                "Wrap each in time, stop when they pass, and never rerun what already passed.",
                "Never run the full test suite on your own initiative.",
            ),
            see=(
                lambda: guides.verification.when_to_stop,
                lambda: guides.verification.make_time_visible,
            ),
        ),
    ),
)

burdens = Section(
    of=reporting,
    summary="When a burden outgrows the change",
    opens="a burden is found that outgrows the change or the task",
    items=(
        Case(
            when="Removing it needs a judgment of cost: size, duplication, a manual step, a missing abstraction",
            do="Do not fix it on sight; restraint says when to fix it and when to put it to the user",
            see=lambda: guides.coding.restraint,
        ),
        Case(
            when="A document is too rotten for a section rewrite, or a burden outgrows your change: a duplicated source, growth with no retirement, repairs on repairs, a gate over budget",
            do="Do not widen your scope: report it as a finding, with the instruction that would authorize the wider work",
        ),
        Case(
            when="It makes the task itself cost far beyond its size",
            do="Stop and put to the user whether to finish the task on it",
            see=lambda: guides.coding.design_before_code,
        ),
    ),
)

always = Section(
    of=reporting,
    summary="Always report",
    items=(
        Point(
            "Knowledge system:",
            why="one line saying this change left it better, unchanged, or worse, and why.",
            more=(
                "Then what locating the change took (files read, searches) against the change's size.",
                "The claims you found false, and the rules you obeyed without finding their reason, with what they cost.",
                "What this session taught that you wrote down, where it went, and every `provisional` requirement written so the user can confirm or correct it.",
                "The briefing's size against the node limit, when this change moved it.",
            ),
        ),
        Point(
            "Code structure:",
            why="one line saying this change left it better, unchanged, or worse, and why.",
            more=(
                "Worse in either line is acceptable only with the user's prior consent, and names what it cost.",
            ),
        ),
        Point(
            "Scope of change:",
            why="the paths changed, grouped by purpose rather than file by file.",
        ),
        Point(
            "Verification:",
            why="what you ran, with its time and result, and what you did not run and why.",
            more=(
                "Separate what you ran yourself from what you only read or inferred.",
                "A negative claim states its boundary: not found in `src/`, never does not exist.",
            ),
        ),
        Point(
            "Guides read:",
            why="each guide you read and the moment you read it, so a moment whose guide was skipped shows.",
        ),
        Point(
            "Open risks and unfinished work:",
            why="anything you could not confirm, left undone, or are unsure of.",
        ),
        Point(
            "Decisions you made for the user:",
            why="each assumption, interpretation, trade-off, and design choice that shapes how the system is used or maintained.",
            more=(
                "Name the rejected alternatives that matter and what you deleted.",
                "State the choice and what would change it.",
            ),
        ),
    ),
)

reflect = Section(
    of=reporting,
    summary="Reflect before reporting",
    items=(
        "Answer these about your own work before writing, and put every answer in the report.",
        "Debt and knowledge problems are always present, so an answer of nothing means you have not looked yet.",
    ),
)

debt_introduced = Section(
    of=reflect,
    summary="Technical debt you introduced",
    opens="the change took a shortcut, added a copy, flag or fallback, or grew the gate or a file",
    items=(
        Question(
            "Where did I take the cheap path: a shortcut, a copy, a special case, a wrapper, a fallback, a flag, a hard-coded value, a skipped edge case?"
        ),
        Question(
            "What did I add that has no exit condition, is a second source of truth, or overlaps an existing proof?"
        ),
        Question(
            "Did the gate time, the test count, or a file's size move because of me?"
        ),
    ),
)

debt_discovered = Section(
    of=reflect,
    summary="Technical debt you discovered",
    opens="you tripped over a cost outside the change",
    items=(
        Question(
            "What did I trip over that costs every later change: a duplicated definition, an unexplained restriction, a slow or flaky check, an asset nobody can retire, a leaking boundary?"
        ),
        Question(
            "Which of these did I not fix, and why: outside the change, not cheap, or not safe?"
        ),
    ),
)

knowledge_introduced = Section(
    of=reflect,
    summary="Knowledge problems you introduced",
    opens="the change altered knowledge, a placement or a norm",
    items=(
        Question(
            "Which strings in my objects are a closed vocabulary, repeat across objects, or are checked by searching text, and what should they be instead?",
            see=objects.what_an_object_buys,
        ),
        Question(
            "Which claim did I leave as prose that a module, decision, or debt would name if it were an object?"
        ),
        Question(
            "Which scripts did I create outside the repo and which non-generic methods or facts costly to redo did I validate, and is each accounted for (saved, proposed if read-only, or confirmed one-off)?",
            more=(
                "Only non-generic items costly to redo that still hold a month later belong in the repository, and the rest stays in this report.",
            ),
        ),
        Question(
            "Did this change establish or alter a file placement, repository norm, or knowledge-maintenance rule that I have not yet recorded in `governance/`?"
        ),
        Question(
            "Which statement did I leave unverified, which document could I not update, and which coupling did I learn and not record?"
        ),
    ),
)

knowledge_discovered = Section(
    of=reflect,
    summary="Knowledge problems you discovered",
    opens="you found a document, fact or convention that was false, unrouted or unstated",
    items=(
        Question(
            "Which document was false, contradictory, duplicated, unrouted, missing, bloated, a copy of the code, or a rule with a name or a date where its reason should be?"
        ),
        Question(
            "Which facts did I find outside a route?",
            more=("Each is a missing or wrong route, whoever walked the detour.",),
        ),
        Question("Is any convention in force that no document states?"),
    ),
)

found = Section(
    of=reporting,
    summary="How to report what you found",
    opens="you found a problem you did not fix",
    items=(
        Point(
            "Put what you did not fix to the user.",
            why="The choice between repairing and leaving it is theirs, not yours.",
            more=(
                "For each, give what it is, the cost of leaving it, the cost of repairing it, how sure you are, your recommendation, and the instruction that authorizes the repair.",
                "An instruction names the work, such as tidy `docs/build.md` or pay down the duplicated config schema.",
                "Until they answer, it lives in the report, not in the repository.",
                "Say so when you introduced it, without waiting to be asked.",
                "When the cause lies outside the project, name its owner: it is reported to that owner, not recorded.",
            ),
            see=lambda: guides.refactoring.deciding,
        ),
        Point(
            "Fix what is cheap, low-risk, and inside your change instead of reporting it.",
            why="Say so in one clause.",
        ),
        Point(
            "Do not invent findings, and do not soften real ones.",
            why="A cost you cannot name is a suspicion: say it is one, or drop it.",
        ),
        Point("Never write a line saying nothing was found."),
    ),
)

form = Section(
    of=reporting,
    summary="Form",
    items=(
        Point(
            "Lead with the outcome and the two structure lines, then what needs the user's decision, then the rest."
        ),
        Point(
            "Write for a reader who has not seen the session.",
            why="No process narration, and no restating the diff.",
            more=(
                "State the scene the report is about, who does what in which situation, in terms the reader can observe before any file, function or field name appears.",
                "Give each project-internal name, such as a file, a function, a field or a coined concept, a plain restatement where it first appears, because the reader has read none of it.",
                "Before sending, ask whether the reader could say from this message alone which scenario it concerns and what they are asked to decide, and if not, rewrite it from the scene.",
                "When the reader says they did not follow, answer shorter and from the scene, never with more detail.",
            ),
        ),
        Point(
            "Keep a category only if it has content.",
            why="Omit empty ones without announcing them.",
        ),
        Point(
            "Order findings by the cost they impose, and give at most the few that matter.",
            why="A long list buries the one that does.",
        ),
        Point("Each item stands alone: what, cost, and what to do."),
    ),
)
