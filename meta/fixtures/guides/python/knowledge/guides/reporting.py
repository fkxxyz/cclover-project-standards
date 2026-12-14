from .._meta import Guide, Point, Section
from . import working

reporting = Guide(summary="Read before each report.", title="Reporting", path="docs/reporting.md")

form = Section(
    of=reporting,
    summary="Form",
    items=(Point("Lead with the outcome.", see=lambda: working.order), Point("Each item stands alone.", see=lambda: working.working)),
)
