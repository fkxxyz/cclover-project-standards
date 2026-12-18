from ._meta import (
    Concept,
    Fact,
    Goal,
    Guide,
    Module,
    Page,
    Problem,
    Quality,
    QualityKind,
    Situation,
    Unknown,
)


class Area(Module):
    def check(self):
        return []


slow = Problem(summary="Changing the shop takes too long")
used = Situation(summary="An agent reads the repository")
change = Goal(summary="Changing the shop stays cheap", solves=(slow,))
fast = Quality(
    summary="A change reaches a shopper quickly",
    kind=QualityKind.MAINT,
    target="Within a day",
    refines=change,
)
safe = Quality(
    summary="A mistake fails where it is cheapest to see",
    kind=QualityKind.MAINT,
    target="A misspelt name fails to compile",
    refines=fast,
)
rerun = Quality(
    summary="Running again computes only what changed",
    kind=QualityKind.PERF,
    target="A rerun costs under a tenth of the first run",
    refines=fast,
)
cheap = Quality(
    summary="Checks are cheap to run", kind=QualityKind.PERF, target="Under a second"
)
broad = Quality(
    summary="The shop is pleasant to work on",
    kind=QualityKind.MAINT,
    target="Unmeasured",
)
mechanism = Fact(summary="A typed name cannot be misspelt")

typed = Concept(
    summary="Names are typed", rule="Type every name.", because=(safe, mechanism)
)
named = Concept(summary="Outputs are named", rule="Name every output.", because=(safe,))
shared = Concept(
    summary="A second run borrows the first", rule="Borrow results.", because=(rerun,)
)
vague = Concept(
    summary="Cite the whole need", rule="Cite what is split.", because=(fast,)
)
doubled = Concept(
    summary="Cite a need and its part", rule="Cite both.", because=(rerun, change)
)
loose = Concept(
    summary="Cite a need and a part of a part", rule="Cite both.", because=(fast, safe)
)
cache = Concept(
    summary="Results are keyed by content", rule="Key by content.", because=(cheap,)
)
builds_on_cache = Concept(
    summary="Only what changed is run", rule="Run what changed.", because=(cheap, cache)
)
pleasant_one = Concept(
    summary="One pleasant thing", rule="Be pleasant.", because=(broad,)
)
pleasant_two = Concept(
    summary="Another pleasant thing", rule="Be pleasant.", because=(broad,)
)
pleasant_three = Concept(
    summary="A third pleasant thing", rule="Be pleasant.", because=(broad,)
)
pleasant_four = Concept(
    summary="A fourth pleasant thing", rule="Be pleasant.", because=(broad,)
)
shared_fact = Concept(
    summary="One mechanism, second user", rule="Use it.", because=(mechanism,)
)
third_user = Concept(
    summary="One mechanism, third user", rule="Use it.", because=(mechanism,)
)
fourth_user = Concept(
    summary="One mechanism, fourth user", rule="Use it.", because=(mechanism,)
)
mystery = Concept(
    summary="An unexplained practice",
    rule="Follow it.",
    because=(Unknown("Asked user; no reason given yet"),),
)
bare_mystery = Concept(
    summary="An unexplained practice without a note",
    rule="Follow it too.",
    because=(Unknown(),),
)
bad_when = Guide(
    title="Bad when",
    summary="Unknown does not satisfy when",
    when=(Unknown("No situation"),),
)
area = Area(
    summary="Application code",
    because=(
        typed,
        named,
        shared,
        vague,
        doubled,
        loose,
        pleasant_one,
        pleasant_two,
        pleasant_three,
        pleasant_four,
        cache,
        builds_on_cache,
        shared_fact,
        third_user,
        fourth_user,
        mystery,
        bare_mystery,
    ),
)
readme = Page(path="README.md", when=used, title="Reasons", summary="Fixture readme")
