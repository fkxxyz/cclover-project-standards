from .._meta import Guide, Point, Section
from .. import guides, skill
from ..requirements.features import engineering, governance
from ..requirements import users

reporting = Guide(
    summary="What to finish before a reply, commit or merge, and what the report holds.",
    when=(users.reporting, users.committing),
    title="Reporting",
    why=(
        users.by_outcome,
        "So the report is the user's only view of what a change cost.",
    ),
    serves=(
        governance.never_none,
        engineering.own_files,
        engineering.walked,
    ),
)

before = Section(
    of=reporting,
    summary="Before you report, commit or merge",
    items=(
        Point(
            "Use what you changed as its user would: finish each story it touches through the real interface, on a test instance or dry run where money or live data is at stake.",
            why="Passing tests show the code does what you meant, not that its user can get the task done.",
            more=(
                "Prefer a fresh sub-agent given only the story and the way in, and report as unverified a story you did not walk.",
                "A story that cannot be finished means the task is not done, and a route where the walker stalls is yours to repair.",
            ),
            see=lambda: guides.irreversible.irreversible,
        ),
        Point(
            "Check the net: no layer over a symptom, no synced copy of derived state, and no addition beside an unchanged neighbour whose shared reason or section should have been redesigned.",
            why="Knowledge, code and tests grow only when information or capability grew.",
            see=lambda: guides.coding.whole,
        ),
        Point(
            "Run the smallest proof and the project's commit checks, and commit only the changes your session made.",
            why="Another session's unfinished work swept into a commit ships half-done under your name.",
            see=lambda: guides.verification.when_to_stop,
        ),
        Point(
            "Unless the project states otherwise, treat it as a small personal project and merge only with fast-forward (`git merge --ff-only`, rebasing first when needed); never create a merge commit or squash.",
            why="A fast-forward keeps history linear and leaves the verified content unchanged, refusing to slip an untested merge past an advancing target branch.",
        ),
        Point(
            "Search the knowledge for the names, paths, commands and terms your change touched, and rewrite the enclosing section of each hit to state what is now true.",
            why="The next session believes whatever you did not update.",
            more=(
                "Write the state, not the change, because history belongs to Git.",
                "Delete what the change orphaned, tests and gates that only assert the removed thing included.",
                "Account for every script you made outside the repository: saved, proposed, or confirmed one-off.",
            ),
            see=(lambda: guides.recording.what_stays, lambda: skill.knowledge_born),
        ),
    ),
)

content = Section(
    of=reporting,
    summary="What the report holds",
    items=(
        Point(
            "One line each on the knowledge system and the code structure: better, unchanged or worse, and why.",
            why="Worse is acceptable only with the user's prior consent, and they see it nowhere else.",
            more=(
                "Add what locating the change took against its size, claims found false, rules obeyed without a reason, and any `provisional` requirement to confirm.",
            ),
        ),
        Point(
            "For an existing fault or change, show Phase 1's literal target and consumer facts, then Phase 2's attack across requirements, boundaries and data; for greenfield design, show the purpose and premises checked.",
            why="Without seeing the literal target put on trial, the user cannot tell whether you solved the cause or sped up a symptom.",
            more=(
                "For any external call or recomputation the proposal still keeps, state which requirement forces it and whether changing that requirement eliminates it.",
                "Then state the scope by purpose, what you ran with its time and result, what you did not run or verify, and what you only read or inferred; a negative claim states its boundary, never does not exist.",
            ),
            see=lambda: guides.defects.answer,
        ),
        Point(
            "Name the decisions you made for the user, what you rejected or deleted, the open risks, and the guides you read and when.",
            why="Each shapes how the system is used or maintained, and they chose none of it.",
        ),
    ),
)

found = Section(
    of=reporting,
    summary="Debt and knowledge problems",
    items=(
        Point(
            "Before writing, ask what your work left or found: cheap paths, second sources, slow or flaky checks, false or missing documents, facts found outside a route.",
            why="There are always some, so an answer of nothing means you have not looked.",
            more=(
                "Say what you introduced without being asked, and fix what is cheap, safe and inside your change, saying so in one clause.",
            ),
        ),
        Point(
            "Put what you did not fix to the user: the cost of leaving and of repairing it, your confidence, your recommendation and the instruction that authorizes it.",
            why="The choice is theirs, and until they answer it lives in the report, not the repository.",
            more=(
                "A cost you cannot name is a suspicion, so say so or drop it, and never write a line saying nothing was found.",
                "When it outgrows your change, as rotten documents or repairs on repairs do, report it instead of widening your scope.",
            ),
            see=lambda: guides.refactoring.deciding,
        ),
    ),
)

form = Section(
    of=reporting,
    summary="Form",
    items=(
        Point(
            "Lead with the outcome, the two structure lines and what the user must decide.",
            why="A long list buries the item that matters, so order findings by cost and omit empty categories.",
        ),
        Point(
            "Write for a reader who saw nothing: start from who does what in which situation, restate each internal name, and narrate no process or diff.",
            why="If they cannot tell which situation it concerns and what to decide, rewrite it from the scene.",
            more=(
                "When they say they did not follow, answer shorter and from the scene, never with more detail.",
            ),
        ),
    ),
)
