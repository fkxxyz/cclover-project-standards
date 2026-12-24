from .._meta import Decision, Fact, Situation
from ..needs import ordered

changing = Situation(summary="An agent is about to change anything.")
releasing = Situation(summary="An agent is about to cut a release.")

memory = Fact(summary="A later session lacks the memory that made the repair worth noticing.")
manual_docs = Decision(
    summary="Human-read guides and release notes stay Markdown",
    because=(memory, ordered),
    options=("Generate from objects",),
)
