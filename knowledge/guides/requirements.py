from .. import guides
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
        ),
        Point(
            "Record what is only not built yet as wanted, and as excluded only what the user rules out.",
            why="An exclusion tells every later session not to build it.",
        ),
        Point(
            "Once a change is authorized, write the result as requirement objects.",
            see=lambda: guides.objects.requirements,
        ),
    ),
)
