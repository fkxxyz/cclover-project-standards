from .._meta import Guide, Point, Section
from .. import guides, skill
from ..requirements.features import engineering, knowledge_system
from ..requirements import product, users

coding = Guide(
    summary="Design what the whole needs, write it into the knowledge, then build it.",
    when=users.code_change,
    title="Design-first coding",
    why=(
        product.rot,
        "Documents, checks and prompts count as code here.",
    ),
    serves=(
        engineering.complexity,
        engineering.users_first,
        knowledge_system.module_guides,
    ),
)

design_before_code = Section(
    of=coding,
    summary="Find what is needed",
    items=(
        Point(
            "Identify the need behind the task's wording, who has it, what outcome they want, and what would make the task smaller or unnecessary.",
            why="An instruction names a solution as often as a need, so propose a better way before you build the one asked for.",
            more=(
                "When the task conflicts with a requirement or constraint, or a missing motive would change the design, stop and put the conflict or the likely motives to the user as concrete options.",
                "Infer only a reason, never who uses a change or what for, and mark an inferred one `provisional=True`, which fails the check until the user confirms it.",
                "When what someone sees or does changes and no story records it, first ask the user to confirm who uses it, what for and how to tell it worked.",
                "Follow each story past the function asked for, to the next step, how it fails and how the user learns of it, and propose what is missing.",
            ),
            see=(lambda: skill.who_you_are, lambda: guides.requirements.working_out),
        ),
        Point(
            "Before searching code read `where <path>`, `area <module>`, its `guide`, and `requirements <topic>` down to the criteria, and state how each is still met.",
            why="A requirement nobody opened breaks unseen; update the module guide when its flow or pitfalls change.",
        ),
        Point(
            "When locating the change takes far more exploration than its size, stop and ask whether to repair that slice first or work on it as it is, with the cost of each.",
            why="The project is then losing control, and working on in silence hides it.",
            see=lambda: guides.refactoring.holding_control,
        ),
    ),
)

whole = Section(
    of=coding,
    summary="Design the whole the change belongs to",
    items=(
        Point(
            "When your change would be one more of a row whose members repeat each other or each answered one occasion, design the row, not the one.",
            why="A project rule or habit that asks for one more is part of what you redesign, since following it is how the row grew.",
            more=(
                "Redesign from what the row is for, so that the next need changes what its members share.",
                "Where that reaches beyond what you were asked to change, put both to the user before you write, because a remark afterwards leaves them one more to undo.",
            ),
        ),
        Point(
            "Set what exists aside, design what the need requires today, and only then compare: nothing is right because it exists, recorded decisions and names included.",
            why="Starting from what exists yields its smallest change, which keeps whatever is wrong with it.",
            more=(
                "Replace instead of adding beside: the old goes in the same change, each fact has one definition or a named source and sync, and what you add names its end.",
                "Before deleting or merging, find why it was added and whether that still holds, because what looks unused to you is often unread.",
                "Never change user-visible behaviour, stored data or money silently, and keep compatibility only when the user decides it for a consumer that exists.",
            ),
        ),
        Point(
            "The area you answer for is what the need reaches, not the lines you expect to edit.",
            why="A change that leaves it as wrong as it was, or wrong in one more place, is not finished.",
            more=(
                "Outside the area, size or duplication alone is no defect, and a real flaw goes to the user.",
                "Where the user is an agent, output is read literally, so it says what happened and refuses what does not apply.",
            ),
            see=lambda: guides.refactoring.deciding,
        ),
    ),
)

record = Section(
    of=coding,
    summary="Settle and record before code",
    items=(
        Point(
            "Name what the design rests on that nobody has observed, and settle it by the cheapest means: reading, documentation, research or a throwaway proof.",
            why="A design over an unknown is a guess.",
        ),
        Point(
            "While a point of the design is undecided, list it with the proposal and neither start nor ask to start.",
            why="Rework after a start costs far more than one more exchange.",
            more=(
                "Lead with the design you would choose from scratch, then any cheaper variant with what it gives up, or the cheap one decides the trade-off unseen.",
            ),
        ),
        Point(
            "Write the design into the knowledge first, requirements, then architecture, then governance, and change no code until it is there.",
            why="What is written is checked against what already binds.",
            more=(
                "Query `governance` for a `Placement` before creating a file, directory or new kind of artifact.",
                "Whatever an agent is meant to use includes what a fresh one reads to get from nothing to its outcome.",
            ),
            see=lambda: guides.recording.placing,
        ),
    ),
)

implement = Section(
    of=coding,
    summary="Implementing",
    items=(
        Point(
            "Build to the design, and when it proves wrong or meets an unknown, stop, settle it and correct the objects first.",
            why="Otherwise the knowledge describes a design that was never built.",
            more=(
                "In the same commit rewrite or delete what your change made false, redundant or obsolete, and anchor new tests to the claims they verify.",
                "Report whether the project's total complexity rose and why that is worth it.",
            ),
        ),
        Point(
            "A small change behind an unchanged boundary, with no new knowledge, edits no objects: settle the need and the row in a few lines and make it.",
            why="The depth follows what the change can damage.",
        ),
    ),
)

design_rules = Section(
    of=coding,
    summary="Design rules",
    items=(
        Point(
            "What you write tighter than usual to stay under a size limit is over it: redesign what it joins.",
            why="The limit guards what a reader takes in, which denser writing leaves unchanged.",
        ),
        Point(
            "Data a requirement says exists is never optional, defaulted or a placeholder: its absence fails by name, and a value is empty only where its concept does not apply.",
            why="Whatever runs with the gap in it removes every reason to close the gap.",
        ),
        Point(
            "A changed requirement and the migration of its data are one change, and a check fails on everything it binds, old as well as new.",
            why="A transition, an exemption or a tolerated old form is a trade-off the user decides, never one you add.",
        ),
    ),
)
