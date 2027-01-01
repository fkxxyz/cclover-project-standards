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
        engineering.two_phases,
        engineering.users_first,
        knowledge_system.module_guides,
    ),
)

design_before_code = Section(
    of=coding,
    summary="Find what is needed",
    items=(
        Point(
            "On an existing system, run Phase 1 (fact-finding): read `where <path>`, `area <module>`, its `guide`, `requirements <topic>` and real data, trace who consumes what you touch, and state a 3-line literal target — no code yet.",
            why="Reading requirements and data alongside the code grounds Phase 2 in facts while avoiding sunk cost in a literal patch.",
            more=(
                "When what someone sees or does changes and no story records it, confirm with the user who uses it, what for, how to tell it worked, and how failure reaches them.",
            ),
            see=(
                lambda: skill.two_phases,
                lambda: guides.requirements.working_out,
                lambda: guides.defects.phase_one,
            ),
        ),
        Point(
            "Run Phase 2 (table-flipping critic) to attack that target — or enter Phase 2 directly for greenfield design or settled facts — treating existing requirements, outputs, boundaries and data formats as suspects, never untouchable.",
            why="A requirement nobody opened breaks silently, while one treated as sacred blocks fixing a flawed design; propose changing a flawed upper layer as concrete options.",
            see=lambda: guides.defects.phase_two,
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
            "Compare your from-scratch design against what exists and replace what failed instead of adding beside it.",
            why="Starting from what exists keeps its assumptions, and leaving the old beside the new creates two sources of truth.",
            more=(
                "The old goes in the same change, each fact has one definition or a named source and sync, and what you add names its end.",
                "Before deleting or merging, find why it was added and whether that still holds, because what looks unused to you is often unread.",
                "Never change user-visible behaviour, stored data or money silently, yet propose changing a flawed contract openly; keep compatibility only when the user decides it for an existing consumer.",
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
            "Skip editing knowledge objects only for a truly local change with no new knowledge, after Phase 2 confirms in a few lines that the requirement, boundary, data model and row behind it survive attack.",
            why="The depth follows what the change can damage, not how few lines the patch looks.",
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
