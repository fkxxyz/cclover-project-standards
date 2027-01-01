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
        "They cannot see how far you thought, so the answer has to show it, in this order and in plain words:",
        Point(
            "What is wrong, as you observed it, against what was expected.",
        ),
        Point(
            "What keeps producing it: the need or habit that made it the natural thing to do, and why each earlier repair left that standing.",
            why="What failed to stop it is a different and lesser answer: it explains how this one got through, not why there was one.",
        ),
        Point(
            "The change that removes that source, recommended first, with any guard after it.",
        ),
        Point(
            "What happens the next time: play the next incident of this kind through the project as you would leave it, and say what the one handling it would naturally do.",
            why="This tests the change before it: when they would again add one more, hide it or skip it, you have treated a symptom, so go back instead of sending it.",
        ),
    ),
)

observe = Section(
    of=defects,
    summary="Observe before you explain",
    items=(
        Point(
            "Read the user's objection as evidence, not as the change to make.",
            why="They point at the instance they could see, so an answer to exactly that leaves the rest for them to find one at a time.",
        ),
        Point(
            "Find the earliest point where reality leaves the expectation, by reproducing it or comparing a case that works with one that fails.",
            why="Everything after that point is consequence.",
            more=(
                "When the expectation itself is unsettled, ask the user and go on only with what does not depend on it.",
            ),
        ),
        Point(
            "Keep what you observed apart from what you infer, and look for the case that would refute your explanation.",
            why="The first coherent story feels like the cause.",
        ),
    ),
)

source = Section(
    of=defects,
    summary="Find what produces it",
    items=(
        Point(
            "Read the history of the thing as one series: what was added each time, and in answer to what.",
            why="A row of similar repairs is itself the defect, because whatever makes each next one look reasonable is still at work, whether that is a habit, a rule of the project or the instruction you were given.",
            more=(
                "When what you were asked to do would be the next in that row, meet its need by the redesign, since the instruction names the outcome and not the row.",
                "Where the redesign reaches beyond what you were asked to change, put both to the user before you write, because a remark afterwards leaves them one more to undo.",
            ),
        ),
        Point(
            "Ask what the thing is for, and whether its present form would be chosen for that today.",
            why="A thing grown by additions serves the incidents that grew it, and nobody decided that it should.",
        ),
        Point(
            "Ask whether someone who followed the project faithfully would have produced it.",
            why="Then the instruction or design they followed is the cause.",
            more=(
                "A rule that was there and did not work is a defect too, and repeating or rewording it leaves the reason it failed.",
            ),
        ),
    ),
)

redesign = Section(
    of=defects,
    summary="Redesign it from its purpose",
    items=(
        Point(
            "Put the existing solution aside, design what its purpose needs, and only then compare the two.",
            why="Starting from what exists yields its smallest change, which keeps the assumption that failed.",
            more=(
                "Replace what failed instead of adding beside it, and prefer a form in which the fault cannot be expressed over one a check catches, and that over words.",
                "Show a cheaper variant only beside the design, with the form in which the fault returns.",
            ),
            see=lambda: guides.coding.coding,
        ),
        Point(
            "When you are corrected again, or it comes back, discard the explanation and the proposal and begin again from the purpose.",
            why="An amended version inherits the misunderstanding, and the user pays for every round.",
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
            "Keep it in proportion: an error whose message gives the fix needs that fix and one look at what produced it.",
            why="Most slips have nothing behind them.",
        ),
    ),
)
