from .._meta import Case, Guide, Point, Section
from .. import guides, skill
from ..requirements.features import governance
from ..requirements import users

recording = Guide(
    summary="What knowledge deserves keeping, where it goes, and how it is written.",
    when=(users.knowledge_change, users.learned),
    title="Writing knowledge",
    why=(
        "Knowledge fails silently: what is stale or bloated is still believed and obeyed, and what a session learned is lost unless it is written down.",
    ),
    serves=(
        governance.written,
        governance.in_same_change,
    ),
)

what_stays = Section(
    of=recording,
    summary="What stays",
    items=(
        Point(
            "Keep a statement only if a fresh agent without it would act differently and could not learn it from what is stated or one cheap read of the code.",
            why="Every session that loads it pays for it, and a copy of the code drifts and buries what only knowledge can say.",
            more=(
                "Delete what is false, duplicated or derivable, and before adding, rewrite the shared reason or redesign the section instead of appending beside an unchanged neighbour.",
                "Leave out generic knowledge, progress, plans, secrets, tool behaviour, other sessions' unfinished work and what belongs to the machine.",
            ),
            see=lambda: guides.environment.what_is_machines,
        ),
        Point(
            "A fresh agent starting from the briefing alone must be able to find, understand and act on all knowledge of lasting value.",
            why="Otherwise decisions, failed attempts, preferences, authorization limits, external assets and recovery routes are redone or violated.",
            more=(
                "That includes scripts and non-generic methods costly to redo that still hold a month later, each with the assumptions that could invalidate it.",
                "Never turn not found in this search into does not exist.",
            ),
        ),
        Point(
            "Every claim carries a reason a later reader can check, and none names who said, chose or approved it.",
            why="A name adds nothing to a sound reason and keeps a stale one obeyed; a quotation is a name too.",
            more=(
                "Write a decision as its trade-off and reason, and when none was given, ask, leaving the check failing rather than inventing one.",
            ),
        ),
    ),
)

at_birth = Section(
    of=recording,
    summary="Write it when it appears",
    items=(
        Point(
            "Note what no document states as it happens: an abandoned approach and where it fails, a script worth redoing, a convention, a correction, a durable need.",
            why="At the end of a task, whatever just entered your context looks important and the rest is gone.",
            more=(
                "A fact you got by searching, guessing or a failed command is a missing route: a defect of the project, not a detour of yours.",
                "When the user corrects a practice that will recur, write it down in that task and say in your reply where.",
            ),
            see=lambda: skill.knowledge_born,
        ),
    ),
)

placing = Section(
    of=recording,
    summary="Where it goes",
    items=(
        Point(
            "Every fact about the architecture or the repository is an object, and what stays Markdown is a `Document` resting on its own `Decision`.",
            why="No mechanism reads loose prose, so it drifts unnoticed, while an object is checked, queried and referenced.",
        ),
        Case(
            when="What users need",
            do="A requirement object under `requirements/`",
            see=lambda: guides.requirements.writing,
        ),
        Case(
            when="How it is built: boundaries, contracts, constraints, runtime procedures",
            do="An object under `architecture/`",
        ),
        Case(
            when="Layout, engineering and verification norms, how knowledge is maintained",
            do="`governance/`: a `Rule` wherever a check can enforce it, else a `Placement` or `Standard`, never a prohibition no real constraint needs",
        ),
        Case(
            when="A weighed choice, a measurement, a failed attempt, an incident",
            do="A `Decision` or `Evidence`, or a dated record linked from what it supports",
        ),
        Case(
            when="A lasting cost carried until someone acts",
            do="A `Debt` naming what makes it worth paying; it exempts nothing and is deleted once paid",
        ),
        Case(
            when="A reusable script or method",
            do="A `Command` of its module or a guide section, with when it stops applying; a fixed invariant becomes a test or `Rule`",
        ),
        Case(
            when="A machine or deployment fact",
            do="The ignored environment files, never guessed",
            see=lambda: guides.environment.the_files,
        ),
        Case(
            when="Progress, task state, open risks, undecided flaws",
            do="Your report only, or the command that derives it",
        ),
        Case(
            when="No stated home yet",
            do="The closest class, marked `provisional` so the check asks the user, rather than dropped",
        ),
    ),
)

writing = Section(
    of=recording,
    summary="Writing an object",
    items=(
        Point(
            "State each fact once, in the object it concerns, and let dependents refer to it.",
            why="A changed premise then finds every dependent, and a deleted one fails the import.",
            more=(
                "A reason is a reference to its premises, and prose holds only the weighing, mechanism or intent that structure cannot say.",
                "A premise whose meaning changes breaks nothing, so run `dependents` on it and correct or delete what no longer holds.",
            ),
        ),
        Point(
            "A rule is one instruction in one sentence that names the criterion or measurable quality it keeps true.",
            why="A broad goal fits any rule, so nobody can judge from it whether a change still meets the rule.",
            more=(
                "Where no criterion fits, add one and have the user confirm it, or delete the rule.",
                "Before a rule says never, only or all, check what the code and requirements still allow, and when shortening one keep every boundary.",
                "A `Standard` prints in every briefing, so it holds only what changes the next choice of nearly every session, and the rest is a `Concept` of its area.",
            ),
        ),
        Point(
            "Run `types` before writing an object: each class carries the question it answers, and an arc42 chapter with nothing to say holds an object saying so.",
            why="Unreminded, you put everything into the class you know best.",
            more=(
                "Create a class only when two instances share fields or a rule applies to all, while one goal or constraint earns an object once something refers to it.",
            ),
        ),
    ),
)

records = Section(
    of=recording,
    summary="Dated records",
    items=(
        Point(
            "A dated record keeps what was known at its date and is corrected with the correction marked, never rewritten to the current state.",
            why="Rewriting hides why earlier choices were made.",
            more=(
                "It keeps inputs, units and method, a negative finding names where it fails and when to revisit it, and a source found is not a mechanism validated.",
                "The object it supports links it, it leaves when nothing cites it, and its provenance is a date and its own commit, never a commit hash in prose.",
            ),
        ),
    ),
)
