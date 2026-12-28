"""A guide, printed by `guide working`, never a file. It cites the page `reporting`, which cites it back: the forward
citation is a lambda."""

from .._meta import Case, Code, Guide, Measure, Point, Question, Rejected, Section, Step
from ..needs import helped, ordered
from . import facts, hand, reporting

working = Guide(
    summary="The order of a change, and the restraint it keeps.",
    when=facts.changing,
    title="Working",
    why=("A change made in the wrong order is redone.", facts.memory),
    serves=(ordered, helped),
)

order = Section(
    of=working,
    summary="Order",
    items=(
        "Keep it proportionate.",
        Step("Name the delta.", how="Say what became true or false."),
        Step(
            "Rewrite the smallest section.",
            more=("Delete what is false.", "Write the state, not the change."),
            see=lambda: reporting.form,
        ),
        Case(
            when="A document is too rotten to rewrite",
            do="Report it as a finding",
            see=hand.the_rule,
        ),
        Case(when="The change is cheap", do="Make it"),
    ),
)

restraint = Section(
    of=working,
    summary="Restraint",
    items=(Point("Later is nobody.", why=facts.memory),),
)

doubts = Section(
    of=restraint,
    summary="Doubts",
    items=(Question("Where did I take the cheap path?", more=("A copy.", "A flag.")),),
)

weighed = Section(
    of=working,
    summary="Weighed",
    items=(
        Rejected(
            "Move the bars",
            why="It tests the alpha's boundaries as well as its timing.",
        ),
        Rejected("A random draw", why="It needs a seed to reproduce."),
        Measure(
            "Recomputing history after a deploy",
            23,
            unit="s",
            method="Six years of minute bars",
        ),
        Measure("Agreement with the plain run", "floating precision"),
        Code("yaml", ("run: fast", "steps: 3")),
        Code("python", ("for i in range(3):", "    print(i)")),
    ),
)

optional = Section(
    of=working,
    summary="Optional",
    opens="the optional case holds",
    items=("Optional content.",),
)
