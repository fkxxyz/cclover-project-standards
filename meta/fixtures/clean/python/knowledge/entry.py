from ._meta import BRIEFING_RULE, Command, Page, Section, Situation
from .requirements import check_cart, view_order

starting = Situation(summary="An agent session starts in this repository.")
agents = Page(
    summary="Before any other action, run the command below and read all of it.",
    path="AGENTS.md",
    when=starting,
    title="Shop",
    serves=(check_cart, view_order),
)
start = Section(summary="Start here", of=agents, items=(Command("python -m knowledge"), BRIEFING_RULE))
