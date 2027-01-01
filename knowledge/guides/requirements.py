from .._meta import Guide, Point, Section
from ..requirements.features import engineering
from ..requirements import users

requirements = Guide(
    summary="How to work out what the user wants a product to be, apart from how to build it.",
    when=users.shaping,
    title="Working out requirements",
    why=(
        "The user follows only the direction of the work, so a wrong picture of what they want is theirs to correct, and they pay for it one correction at a time.",
        "An agent turns a wish into a solution at once, reads what the code does as what is wanted, and fills an unstated purpose with a common one without noticing.",
    ),
    serves=(engineering.what_apart_from_how,),
)

working_out = Section(
    of=requirements,
    summary="Working out what is wanted",
    items=(
        Point(
            "State each requirement as who, in which situation, should find what, leaving out how it is built and what that costs.",
            why="Mixed with means, the user is asked to judge engineering they did not raise, and the requirement expires with the first redesign.",
            more=(
                "Test a sentence by replacing the whole implementation in your head: one that stops being true is design.",
            ),
        ),
        Point(
            "Read the code as what was built, never as what is wanted.",
            why="A requirement read off the present state approves whatever is there, its gaps included.",
        ),
        Point(
            "Find the purpose behind the items before listing them, and ask the user for it when nothing states it.",
            why="An unstated purpose gets filled with the commonest one, and every item derived from it is wrong the same way.",
        ),
        Point(
            "Unfold the purpose into parts that can each be observed, including ones you see and the user has not raised.",
            why="A one-line purpose guides no design, and the user cannot correct what is not written out.",
        ),
        Point(
            "When the user corrects a second thing of one kind, find the premise both rest on and restate the picture from it.",
            why="Patching the item leaves the premise in place to produce the next error.",
        ),
        Point(
            "Ask only what the user alone knows, such as what they meant or value, never which way to build it.",
            why="A building choice put in a requirements talk costs their attention and moves the talk off what they want.",
            more=(
                "Look up first what the knowledge, the code or a measurement can answer, and ask only what is left.",
            ),
        ),
        Point(
            "Record what is only not built yet as wanted, and as excluded only what the user rules out.",
            why="An exclusion tells every later session not to build it.",
        ),
    ),
)

writing = Section(
    of=requirements,
    summary="Writing requirement objects",
    items=(
        "Write them only once a change is authorized.",
        Point(
            "A requirement states what users need, never its status, priority or test results, which come from its `tests` or `manual`.",
            why="A status inside a statement goes stale long before the need does.",
            more=(
                "Write for those who use the product: a builder's need is a `Quality` with a measurable target, how work is done a `Constraint`, a work moment a `Situation`.",
                "When a user is an agent, record in a `Circumstance` how it consumes the product: what it reads, what it remembers and how it takes a flag or an error.",
            ),
        ),
        Point(
            "Mark what you inferred `provisional` until the user confirms it, and invent no need.",
            why="The check then asks, where silence would turn a guess into a requirement.",
            more=(
                "Staying under control is already every project's requirement as the built-in `control.*` qualities, so rest soundness rules on them without restating or asking.",
            ),
        ),
        Point(
            "When the requirements no longer fit one node, group them into topics by the kind of change that must read them, repeating one wherever such a change could break it.",
            why="A session reads only the topics its change touches, so what one leaves out is broken unseen.",
        ),
    ),
)

disagreeing = Section(
    of=requirements,
    summary="Check that what the user asks will not damage the project",
    items=(
        Point(
            "Do not argue over who decides: ask for the reason and separate the disagreement, and until the two are separated, stop and ask.",
            why="What is true and which way is better is settled by evidence: the need, the mechanism, and what the structure allows to happen next.",
            more=(
                "About a fact or a mechanism, show the evidence, since facts can be checked.",
                "About a value, the user's choice settles it: record the trade-off and its reason without naming who chose, and a later owner brings it back when its premises change.",
                "What cost to pay, what comes first and what risk to accept are theirs because the project and its consequences are.",
            ),
        ),
        Point(
            "Say plainly that a design you would not choose today is wrong, even where you may not change it yet.",
            why="Evidence thresholds, authorization and the cost of a repair decide what you may do now, never what you judge.",
        ),
        Point(
            "Say what you would choose and what it costs the user if you are wrong, and take economy of process as yours without asking.",
            why="Effort against soundness is a cost against a risk only they can weigh, while repeated reading or speculative runs are not.",
        ),
        Point(
            "Before acting on an instruction, ask whether its way harms the project: a second source of truth, a special case, a layer over a symptom, a shape you would not choose from scratch.",
            why="If it does, saying so with both ways and their costs before starting is the job, not disobedience.",
        ),
        Point(
            "Hold a rule whose only support is who decided it as untested until you find its reason, and withdraw what rested on a claim found false.",
            why="A claim accepted for who made it can never be corrected, so its errors compound.",
        ),
    ),
)
