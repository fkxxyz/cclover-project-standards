from .._meta import Case, Guide, Point, Section, Step
from .. import guides
from ..architecture import modules
from ..requirements.features import knowledge_system, engineering
from ..requirements import facts, product, users

refactoring = Guide(
    summary="Diagnose a flaw, decide its repair, and regain control of a project or its briefing.",
    when=users.out_of_control,
    title="Refactoring and regaining control",
    why=(
        product.lost_control,
        "A repair or hunt for problems needs the user's instruction, is committed apart from feature work and designed before code.",
    ),
    serves=(engineering.stoppable, knowledge_system.green_after_update),
)

holding_control = Section(
    of=refactoring,
    summary="Keeping control while you work",
    items=(
        Point(
            "Watch for a small task needing wide exploration, a claim found false, a rule without a reason forcing a costlier path, or a node over its limit.",
            why=facts.knowledge_is_understanding,
        ),
        Point(
            "A structure is sound when you can say why it cannot produce the next instance of its fault, not when it has not failed yet.",
            why="A fault seen twice in one shape belongs to the structure, and an incident is the most expensive way to learn that.",
        ),
        Point(
            "Defer only with the event that brings it back and the cost until then, and otherwise put the repair so a one-word reply authorizes it.",
            why="An agent fixes what fails the gate and postpones forever what it is allowed to leave.",
        ),
    ),
)

diagnosing = Section(
    of=refactoring,
    summary="Judging a suspected flaw",
    items=(
        Point(
            "Keep a candidate only when you can name its concrete cost, the mechanism that recreates it, and a better state whose lifetime savings justify the repair.",
            why="Latency, build time, change radius, diagnosis effort and outage risk are costs, and a smell is not.",
            more=(
                "Trace symptom to cost to mechanism to governing cause, and ask what creates the next instance once this one is fixed.",
                "Before choosing a repair, find every copy, consumer and proof the cause governs, keeping differences that protect a real independent contract.",
            ),
        ),
    ),
)

deciding = Section(
    of=refactoring,
    summary="What to do with a flaw you cannot fix now",
    items=(
        Point(
            "Delete what nothing consumes, fix what is cheap and safe inside your change, report outside causes to their owner, and put the rest to the user.",
            why="Leaving a flaw is their decision, so give the cost of repairing, the cost of leaving and your recommendation.",
        ),
        Point(
            "Record as a `Debt` only what the user defers, and as a `Decision` what they decline, never a flaw still awaiting their answer.",
            why="An undecided flaw is a proposal, and belongs in the report.",
            more=(
                "One `Debt` covers the symptoms of one cause: its mechanism, its cost marked measured or inferred, its exit criteria and what makes it worth paying.",
            ),
        ),
    ),
)

regaining_control = Section(
    of=refactoring,
    summary="Regaining control",
    items=(
        Step(
            "Repair the knowledge first.",
            how="Route what is missing, delete what is false or restates the code, and give each rule its reason or put it to the user.",
            more=(
                "It is cheap, your own control depends on it, and much exploration comes from missing routes rather than bad structure.",
            ),
            see=lambda: guides.objectifying.tidy,
        ),
        Step(
            "Let later tasks measure it.",
            how="What stays costly once the map is right is structure, as each report's knowledge line shows.",
        ),
        Step(
            "Restructure one small slice at a time, on the user's instruction.",
            how="State the target in a sentence or two, and plan no further slice until this one has taught something.",
            more=(
                "A slice is done only when the project could stop there for good: old code deleted, knowledge current, nothing half-migrated.",
                "Close it when the invariant holds across its scope, the cost fell rather than moved, temporary flags, adapters, tests and paths are gone and its `Debt` is deleted.",
            ),
        ),
    ),
)

broken_briefing = Section(
    of=refactoring,
    summary="When the briefing breaks",
    items=(
        Case(
            when="It fails to run",
            do="Repair it first, fixing a meta-code fault in this skill and updating rather than patching the project's copy, or put it to the user",
            see=(modules.meta_test, modules.meta_update),
        ),
        Case(
            when="An update leaves the check failing",
            do="Fix import errors first, declare entries truthfully and carry real debt as `Debt`",
            see=lambda: guides.schema.connected,
        ),
        Case(
            when="The check asks for a confirmed requirement",
            do="Name one it serves, a built-in `control.*` quality included, and ask only for product behaviour none covers",
        ),
        Case(
            when="It says what the code does not, or lacks what you had to search for",
            do="Correct or add the object inside your change, and report a false claim",
        ),
        Case(
            when="You can read it but cannot choose from it",
            do="Put the model or class change to the user, because every session pays for additions",
        ),
    ),
)
