"""A page: a file for a reader that cannot run a command. It cites the guide `working`, and is cited by it."""

from .._meta import Code, Command, Document, Page, Point, Principle, Section
from ..needs import told_read
from . import facts, working

reporting = Page(
    summary="How to report, for a person.",
    title="Reporting",
    serves=(told_read,),
    path="docs/reporting.md",
    when=facts.releasing,
    front=(("name", "reporting"), ("description", "Use before each report.")),
)

form = Section(
    of=reporting,
    summary="Form",
    items=(
        Point("Lead with the outcome.", see=lambda: working.order),
        Point("Each item stands alone.", see=lambda: working.working),
    ),
)

notes = Document(
    summary="Release notes",
    path="docs/notes.md",
    when=(facts.changing, facts.releasing, "When a user asks what changed."),
    because=facts.manual_docs,
)

read = Section(
    of=reporting,
    summary="Read",
    items=(
        lambda: working.working,
        notes,
        Command("git clone https://example.com/project"),
        Command("python -m knowledge guide working"),
        Code("python", ("import knowledge", "knowledge.render()")),
    ),
)

why = Section(
    of=reporting,
    summary="Why",
    items=(
        Principle(
            "Later is nobody.",
            because=(
                "The session holding the context is the cheapest moment to repair.",
                facts.memory,
            ),
            so=("Put the repair to the user in the same message.",),
            see=lambda: working.restraint,
        ),
        Principle(
            "A structure is sound when you can say why it cannot fail again.",
            so=("Absence of failure measures luck.",),
        ),
    ),
)
