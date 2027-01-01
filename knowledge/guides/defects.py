from .._meta import Guide, Point, Section
from .. import guides
from ..requirements.features import engineering
from ..requirements import users

defects = Guide(
    summary="From something that is wrong to a change after which nothing of its kind comes back.",
    when=users.defect,
    title="Defects",
    why=(
        "What is reported is a symptom: something made it the natural thing to happen, and while that remains it comes back another way.",
        "Treating the symptom ends in something visible, a green check, a closed gap, an answered message, while nothing shows that the cause is untouched, so the work feels finished too early.",
        "Code, a document, a rule and an agent's own conduct all go wrong this way.",
    ),
    serves=(engineering.cause_named,),
)

answer = Section(
    of=defects,
    summary="What the user must be able to read in your answer",
    items=(
        "They cannot see how far you thought, so the answer has to show both phases, in this order and in plain words:",
        Point(
            "Phase 1 (facts and literal target): what requirements and data samples say, what runs, which output or failure rule consumes each major cost, and the 3-line literal fix as a target to attack.",
            why="Without named consumers and an explicit target, Phase 2 has nothing concrete to overturn.",
        ),
        Point(
            "Phase 2 (table-flipping attack on that target): how you tried to overturn it across unconsumed work, requirements, boundaries and source of truth, and data model, and why earlier repairs left the real source standing.",
            why="Calling an upper layer reasonable without proving its consumer, or blaming a missing gate or timeout, is treating a symptom.",
            more=(
                "For every external call or recomputation your recommended design still keeps, state what requirement forces it and whether changing that requirement would eliminate it.",
            ),
        ),
        Point(
            "The design that removes that source, recommended first, with any guard after it.",
        ),
        Point(
            "What happens the next time: play the next incident of this kind through the project as you would leave it, and say what the one handling it would naturally do.",
            why="This tests the change before it: when they would again add one more, hide it or skip it, you have treated a symptom, so go back instead of sending it.",
        ),
    ),
)

phase_one = Section(
    of=defects,
    summary="Phase 1 — Fact-finding",
    items=(
        Point(
            "First step after the briefing — before any profiler, timing script or code search — read the project's requirements for the touched area and real samples of the stored data.",
            why="Jumping straight into profiling anchors you to the existing code while leaving you blind to what the product actually needs and stores.",
        ),
        Point(
            "Trace what actually runs and costs time, and record for each major step or cross-repo call the exact output line or failure rule of this command that consumes it.",
            why="Work whose result is neither shown to the user nor fails a check is unconsumed work, never something to optimise.",
            more=(
                "Read the user's request as evidence of a symptom, never as the problem boundary.",
                "Keep what you observed apart from what you infer, and find the earliest point where reality leaves purpose.",
            ),
        ),
        Point(
            "Close Phase 1 by writing the most direct literal fix in at most three lines, labelled as a target to attack — do not code, prototype or benchmark it yet.",
            why="Building a speedup prototype before Phase 2 creates sunk cost and biases you to defend a symptom fix.",
        ),
    ),
)

phase_two = Section(
    of=defects,
    summary="Phase 2 — Table-flipping critic",
    items=(
        Point(
            "Switch roles: treat Phase 1's target as a symptom fix and try to overturn it across four attacks — unconsumed work, requirements, boundaries and source of truth, then data model.",
            why="When investigation and critique are mixed, the concrete profiling path wins every time; only an explicit attack breaks out of the current frame.",
            more=(
                "Unconsumed work: anything Phase 1 showed has no consumer in this command must be removed from it, not sped up.",
                "Requirements and contracts: treat existing requirements, outputs and adjacent repos as suspects, not weapons that stop at making code match them; verbatim output preservation is never proof of a good fix.",
                "Surviving dependencies: for every external call, subprocess or recomputation your design still keeps, name the requirement forcing it and put changing that requirement to eliminate the whole call first.",
                "Boundaries and frozen data: if a read or check runs another repo's code or recomputes facts about frozen records, treat that as a boundary or data defect.",
                "Source of truth: disk holds only a single source fact or an immutable historical record, never a synced copy of a derived conclusion.",
                "Only if every attack fails — with evidence for each — may the literal target survive.",
            ),
        ),
        Point(
            "Read the history of the thing as one series, and ask whether someone following the project faithfully would have produced it.",
            why="A row of similar repairs or a rule that failed to work is itself the defect; repeating or rewording a failed rule leaves why it failed.",
            see=lambda: guides.coding.whole,
        ),
        Point(
            "Design what the purpose needs from scratch, replace what failed instead of adding beside it, and if corrected again discard the proposal and restart from purpose.",
            why="An amended version inherits the failed assumption; prefer a form where the fault cannot be expressed over a check, and that over words.",
            more=(
                "Show a cheaper variant only beside the design, with the form in which the fault returns.",
            ),
            see=lambda: guides.coding.coding,
        ),
    ),
)

prove = Section(
    of=defects,
    summary="Prove it on the fault, not on the signal",
    items=(
        Point(
            "Run again what failed, then try the same cause in a different form.",
            why="The reported case passing shows only that the symptom is gone.",
            more=(
                "Keep a test only where the design cannot hold the constraint.",
                "For guidance, the proof is an agent without this conversation doing the task right.",
            ),
            see=lambda: guides.verification.admitting,
        ),
        Point(
            "Only treat a fault as an isolated slip after Phase 2's quick attack finds no unconsumed work, requirement, boundary or data flaw behind it.",
            why="Calling a symptom a slip before running Phase 2 is how recurring design flaws stay hidden.",
        ),
    ),
)
