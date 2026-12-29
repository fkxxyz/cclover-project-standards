from .._meta import Case, Guide, Point, Section, Step
from .. import guides, skill
from ..architecture import modules
from ..requirements.features import knowledge_system, engineering
from ..requirements import facts, product, users
from . import objects, recording

refactoring = Guide(
    summary="How to diagnose a flaw, decide whether to repair or defer it, regain control of a project or its briefing, and close a repair.",
    when=users.out_of_control,
    title="Refactoring and regaining control",
    why=(
        product.lost_control,
        "A repair, refactor or hunt for problems is authorized by the user's instruction, committed apart from feature work, and follows the design-before-code order.",
    ),
    serves=(engineering.stoppable, knowledge_system.green_after_update),
)

diagnosing = Section(
    of=refactoring,
    summary="How to investigate a suspected structural flaw",
    opens="a flaw is suspected and its cost, cause or scope is not yet known",
    items=(
        Point(
            "Find: search for violations of the design rules, assets nobody can retire or delete because their reason is unrecorded, coordination growing faster than linearly at 3x scale, and areas where a small change needs wide exploration.",
            see=lambda: guides.coding.design_rules,
        ),
        Point(
            "Qualify: keep a candidate only when you can state its concrete cost, the mechanism that repeatedly creates it, what part is avoidable, the better state reachable inside this system, and whether lifetime savings justify the repair.",
            why="Weigh cost times recurrence times scope times remaining lifetime times risk against effort and regression risk, remembering that a small per-instance cost can be material at scale.",
            more=(
                "Concrete costs are latency, CPU, memory, build time, manual effort, change radius, diagnosis effort, outage risk and release risk, never a smell.",
                "Press so what until the cost is concrete: a 1,400-line test module is a trigger, whereas every local change loading unrelated fixtures and hiding failure ownership is a burden.",
            ),
        ),
        Point(
            "Trace symptom -> cost -> mechanism -> governing cause -> better state, asking what creates the next instance once this one is fixed.",
            why="Prefer the cause explaining several instances without inventing a common one: large dispatch functions point at scattered responsibilities, and one redundant test points at overlapping proofs across layers.",
        ),
        Point(
            "Scope: before choosing a repair, find the whole governed scope across duplicated definitions, consumers, proof layers, platforms and lifecycle stages.",
            why="Evidence scope is not repair scope, and differences that protect a real independent contract stay.",
        ),
    ),
)

deciding = Section(
    of=refactoring,
    summary="What to do with a flaw you cannot fix now",
    opens="a flaw is found that cannot be repaired inside your change",
    items=(
        Point(
            "Decide in order: delete what nothing consumes, fix now what is cheap and low-risk inside your change, report to its owner what has its lever outside the system, and otherwise put the choice to the user.",
            why="Repairing is on the user's instruction and leaving it is their decision, not yours, so give the cost of repairing, the cost of leaving, and your recommendation so they can repair, schedule or decline it.",
        ),
        Point(
            "Record only what the user has decided to defer or decline, as a Debt object (or Decision when permanently declined), never an undecided flaw.",
            why="A flaw not yet decided is a proposal awaiting the user's reply and lives in the report, not in the repository, and a recorded debt exists only when a later reader would act differently.",
            more=(
                "One Debt object covers many symptoms of the same cause, stating the mechanism, the cost until paid (each part marked measured, inferred or unknown), the repair direction, the exit criteria, and the condition that makes it worth paying.",
                "Measurements and experiments supporting it are Evidence objects or dated records linked from the debt.",
            ),
            see=(objects.lifecycles, recording.records),
        ),
    ),
)

regaining_control = Section(
    of=refactoring,
    summary="Regaining control",
    items=(
        Point(
            "When the project is losing control, repair in three steps, knowledge first and one small slice at a time.",
            why="Agents find where to edit before code is restructured, and each slice leaves the project able to stop there for good.",
            see=lambda: skill.largest_risk,
        ),
        Step(
            "Repair the knowledge first.",
            how="Fix the briefing and its objects, documents and prompts: route what is missing, correct or delete what is false, cut what is bloated or restates the code, and give each rule its reason or put it to the user.",
            more=(
                "It is cheap, the agent's own control depends on it, and much exploration is missing routes rather than bad structure.",
            ),
            see=lambda: guides.objectifying.tidy,
        ),
        Step(
            "Let later tasks measure it.",
            how="The knowledge-system line each report states shows whether the knowledge was the problem.",
            more=(
                "What stays costly once the map is right is structure: a change that must touch many places however well it is documented.",
            ),
            see=lambda: guides.reporting.reporting,
        ),
        Step(
            "Restructure one small slice at a time, starting with the slice the current task touches when there is one.",
            how="State the target direction in a sentence or two in the design knowledge without planning further slices, because a plan written before the first slice teaches anything goes stale.",
            more=(
                "A slice is done only when the project could stop there for good: its old code deleted, its knowledge current, nothing half-migrated for a later reader to tell apart.",
                "The next slice is chosen after this one, from what it taught and what later tasks cost, on the user's instruction.",
            ),
        ),
    ),
)

briefing_breaks = Section(
    of=refactoring,
    summary="When the briefing breaks",
    opens="the briefing fails to run or misleads you",
    items=(
        Case(
            when="It fails to run",
            do="Repair it as the first step of your task, fixing any meta-code fault in this skill and running its `meta/update` rather than patching the project's copy, or stop and put it to the user if that is not cheap",
            see=(modules.meta_test, modules.meta_update),
        ),
        Case(
            when="A `meta/update` leaves the check failing",
            do='Fix import errors first, taking current forms from `guide schema` (a command to run is a `Command`, other code lines are `Code("bash", lines)`), declare entries truthfully, and carry real debt as `Debt`',
        ),
        Case(
            when="The check asks for a confirmed requirement",
            do="Name the one it serves, the project's own or a built-in `control.*` quality (`list Quality`), and ask the user only for product behaviour none of them covers, as who does what and when",
        ),
        Case(
            when="It is false: it says what the code does not",
            do="Correct the object inside your change, and report it as a false claim",
        ),
        Case(
            when="It is missing something: you found what you needed by searching",
            do="Write the missing object or summary inside your change",
        ),
        Case(
            when="You can read it but cannot choose from it",
            do="Put the model or class change to the user, making any meta-code change in this skill for an observed problem because every session pays for additions",
        ),
    ),
)

closing = Section(
    of=refactoring,
    summary="What must hold before a repair is done",
    opens="a repair is ready to close",
    items=(
        Point(
            "Close a repair only when all five conditions hold, and never let an overrun against the estimate block closure.",
            why="Note actual cost against estimate for later decisions rather than leaving the repair open.",
            more=(
                "The invariant holds across the governed scope, rediscovered now.",
                "The original cost is re-measured where practical and was reduced rather than moved to another dimension.",
                "Flags, tests, fixtures, adapters, migration code and temporary paths the repair needed are retired.",
                "Each remaining copy of a shared fact has a known source, maintainer and sync mechanism.",
                "The Debt object tracking the flaw is deleted.",
            ),
        ),
    ),
)

holding_control = Section(
    of=refactoring,
    summary="Keeping control while you work",
    opens="a small task needs much reading, a document proves wrong, or a rule without a reason forces a costlier path",
    items=(
        Point(
            "Watch for it: a small task needing wide exploration, a document's claim found false, a rule without a reason forcing a costlier path, a node over its limit.",
            why=facts.knowledge_is_understanding,
        ),
        Point(
            "A structure is sound when you can say why it cannot produce the next instance of its fault, not when it has not failed yet.",
            why="Absence of failure measures luck, and where a failure costs money or trust an incident is the most expensive way to learn.",
            more=(
                "A fault that has appeared twice in one shape belongs to the structure, however each instance was fixed.",
            ),
        ),
        Point(
            "Defer only with the event that brings it back and the cost until then stated, and otherwise put the repair to the user so a one-word reply authorizes it.",
            why=facts.postponed,
        ),
    ),
)
