from ._meta import (
    Concept,
    Criterion,
    DirectoryFileLimit,
    EveryFileIsDocument,
    EveryFileIsUsed,
    EveryPathHasPart,
    EveryTestIsReferenced,
    FileLineLimit,
    Fact,
    Feature,
    Goal,
    Guide,
    Module,
    Page,
    Problem,
    Quality,
    QualityKind,
    Situation,
    Standard,
    Story,
    User,
    control,
)


class OwnLines(FileLineLimit):
    pass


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
developer = User(summary="A person who changes the shop")
changing = Feature(summary="Changing the shop", serves=(change,))
edit = Story(summary="Change the shop", of=changing, user=developer, want="Change it", so_that="Shoppers get it")
edited = Criterion(summary="A change reaches the shop", of=edit, manual="Make a change and load the shop")

typed = Concept(
    summary="Names are typed",
    rule="Type every name.",
    because=(safe, mechanism),
    why="An untyped name takes any value, so a misspelt one reaches the shop instead of failing to compile.",
)
named = Concept(
    summary="Outputs are named",
    rule="Name every output.",
    because=(safe,),
    why="An unnamed output is found only by its shape, so a change to one breaks another unnoticed.",
)
shared = Concept(
    summary="A second run borrows the first",
    rule="Borrow results.",
    because=(rerun,),
    why="Running the same input twice would pay for the work again, so a rerun would cost as much as the first run.",
)
vague = Concept(
    summary="Cite the whole need",
    rule="Cite what is split.",
    because=(fast,),
    why="A rule that cites the whole need cannot be judged when one of its parts changes.",
)
doubled = Concept(
    summary="Cite a need and its part",
    rule="Cite both.",
    because=(rerun, fast),
    why="A rule that cites a need and its part names one dimension twice, so the reader cannot tell which it rests on.",
)
loose = Concept(
    summary="Cite a need and a part of a part",
    rule="Cite both.",
    because=(fast, safe),
    why="A rule that cites a need and a part of a part names one dimension twice, so the reader cannot tell which it rests on.",
)
cache = Concept(
    summary="Results are keyed by content",
    rule="Key by content.",
    because=(cheap,),
    why="A result keyed by anything else is returned for the wrong input, so the rerun differs from the first.",
)
builds_on_cache = Concept(
    summary="Only what changed is run",
    rule="Run what changed.",
    because=(cheap, cache),
    why="Running what did not change costs the full run again, so checks stop being cheap.",
)
pleasant_one = Concept(
    summary="One pleasant thing",
    rule="Be pleasant.",
    because=(broad,),
    why="A shop that is unpleasant to work on is changed less often, so its quality drifts.",
)
pleasant_two = Concept(
    summary="Another pleasant thing",
    rule="Be pleasant.",
    because=(broad,),
    why="A shop that is unpleasant to work on is changed less often, so its quality drifts.",
)
pleasant_three = Concept(
    summary="A third pleasant thing",
    rule="Be pleasant.",
    because=(broad,),
    why="A shop that is unpleasant to work on is changed less often, so its quality drifts.",
)
pleasant_four = Concept(
    summary="A fourth pleasant thing",
    rule="Be pleasant.",
    because=(broad,),
    why="A shop that is unpleasant to work on is changed less often, so its quality drifts.",
)
shared_fact = Concept(
    summary="One mechanism, second user",
    rule="Use it.",
    because=(mechanism, edited),
    why="A second mechanism for the same thing would have to be kept beside the first.",
)
third_user = Concept(
    summary="One mechanism, third user",
    rule="Use it.",
    because=(mechanism, edited),
    why="A second mechanism for the same thing would have to be kept beside the first.",
)
fourth_user = Concept(
    summary="One mechanism, fourth user",
    rule="Use it.",
    because=(mechanism, edited),
    why="A second mechanism for the same thing would have to be kept beside the first.",
)
bad_when = Guide(
    title="Bad when",
    summary="A number is no situation",
    when=(5,),
    serves=(rerun,),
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
    ),
    satisfies=(safe, rerun, cheap, broad, edit),
)
readme = Page(path="README.md", when=used, title="Reasons", summary="Fixture readme")
lines = FileLineLimit(summary="Code stays short", globs=("**/*.py",))
entries = DirectoryFileLimit(summary="Directories stay small")
documents = EveryFileIsDocument(summary="Documents stay registered")
used_files = EveryFileIsUsed(summary="Code stays used")
tests_named = EveryTestIsReferenced(summary="Tests stay claimed", glob="tests/**")
paths = EveryPathHasPart(summary="Paths stay owned", exclude=("README.md", "knowledge/**"))
own_lines = OwnLines(summary="A project's own rule", globs=("**/*.py",))
host_free = Standard(
    summary="No host in the repository",
    rule="Bind every host outside Git.",
    because=(control.machine_apart,),
    why="A host committed to the repository binds every other machine to it, and a session then asks for what it could have found.",
)
catch_all = Standard(
    summary="Cite staying under control as a whole",
    rule="Stay under control.",
    because=(control.under_control,),
    why="A rule that names the whole of control cannot say which dimension it keeps, so no change can tell whether it still holds.",
)
