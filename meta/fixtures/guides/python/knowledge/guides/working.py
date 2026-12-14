"""Cites `reporting`, which cites this guide back: the forward citation is a lambda."""

from .._meta import Case, Guide, Point, Question, Section, Step
from . import hand, reporting

working = Guide(
    summary="Read before changing anything.",
    title="Working",
    why=("A change made in the wrong order is redone.",),
    path="docs/working.md",
)

order = Section(
    of=working,
    summary="Order",
    items=(
        "Keep it proportionate.",
        Step("Name the delta.", how="Say what became true or false."),
        Step("Rewrite the smallest section.", more=("Delete what is false.", "Write the state, not the change."), see=lambda: reporting.form),
        Case(when="A document is too rotten to rewrite", do="Report it as a finding", see=hand.the_rule),
        Case(when="The change is cheap", do="Make it"),
    ),
)

restraint = Section(of=working, summary="Restraint", items=(Point("Later is nobody.", why="The session holding the context is the cheapest moment."),))

doubts = Section(of=restraint, summary="Doubts", items=(Question("Where did I take the cheap path?", more=("A copy.", "A flag.")),))
