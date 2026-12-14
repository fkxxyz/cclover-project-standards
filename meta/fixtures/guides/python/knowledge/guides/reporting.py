"""A page: a file for a reader that cannot run a command. It cites the guide `working`, and is cited by it."""

from .._meta import Command, Page, Point, Principle, Section
from . import working

reporting = Page(
    summary="How to report, for a person.",
    title="Reporting",
    path="docs/reporting.md",
    front=(("name", "reporting"), ("description", "Use before each report.")),
)

form = Section(
    of=reporting,
    summary="Form",
    items=(Point("Lead with the outcome.", see=lambda: working.order), Point("Each item stands alone.", see=lambda: working.working)),
)

read = Section(
    of=reporting,
    summary="Read",
    items=(lambda: working.working, Command("git clone https://example.com/project"), Command("python -m knowledge guide working")),
)

why = Section(
    of=reporting,
    summary="Why",
    items=(
        Principle(
            "Later is nobody.",
            because=("The session holding the context is the cheapest moment to repair.", "A later session lacks the memory that made the repair worth noticing."),
            so=("Put the repair to the user in the same message.",),
            see=lambda: working.restraint,
        ),
        Principle("A structure is sound when you can say why it cannot fail again.", so=("Absence of failure measures luck.",)),
    ),
)
