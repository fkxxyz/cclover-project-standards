"""A page: a file for a reader that cannot run a command. It cites the guide `working`, and is cited by it."""

from .._meta import Command, Page, Point, Section
from . import working

reporting = Page(summary="How to report, for a person.", title="Reporting", path="docs/reporting.md")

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
