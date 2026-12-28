from .._meta import Decision, Fact, Rejected, Situation
from ..needs import followed

changing = Situation(summary="An agent is about to change anything.")
releasing = Situation(summary="An agent is about to cut a release.")

memory = Fact(summary="A later session lacks the memory that made the repair worth noticing.")
manual_docs = Decision(
    summary="Human-read guides and release notes stay Markdown",
    because=(memory, followed),
    why="Without it a later session rewrites a guide a person already read, because no session remembers making it.",
    options=(
        Rejected(
            "Generate from objects",
            why="A generated guide reads as a list of objects, not as words a person reads.",
        ),
    ),
)
