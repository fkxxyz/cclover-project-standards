from ._meta import Criterion, Feature, Goal, Module, Quality, QualityKind, Situation, Story, User


class Part(Module):
    paths: tuple = ()

    def check(self):
        return []

    def owns(self, path):
        return max(
            (len(p) for p in self.paths if path == p or path.startswith(p + "/")),
            default=0,
        )


user = User(summary="A person who buys")
moment = Situation(summary="The buyer pays")
sell = Goal(summary="Sell goods")
fast = Quality(
    summary="Checkout stays quick",
    kind=QualityKind.PERF,
    target="Under 300 ms",
    refines=sell,
)
quick = Quality(
    summary="The first page loads quickly",
    kind=QualityKind.PERF,
    target="Under 100 ms",
    refines=fast,
)
cheap = Quality(
    summary="Keeping it cheap to run",
    kind=QualityKind.PERF,
    target="Under a cent",
)
safe = Quality(
    summary="Checkout stays safe",
    kind=QualityKind.SEC,
    target="Under one breach",
    refines=sell,
)
buying = Feature(summary="Buying goods", serves=(sell,))
pay = Story(
    summary="Pay for goods",
    of=buying,
    user=user,
    situation=moment,
    want="Pay in one page",
    so_that="Leaving costs nothing",
)
seen = Criterion(summary="The payment shows", of=pay, manual="Look at the receipt")
root = Part(
    summary="The shop root",
    paths=(
        "src",
        "knowledge/views.py",
        "knowledge/views.ts",
        "knowledge/root_rule.py",
        "knowledge/root_rule.ts",
    ),
    satisfies=(pay,),
)
part = Part(
    summary="The quick part",
    paths=(
        "src/part.py",
        "knowledge/part_rule.py",
        "knowledge/part_rule.ts",
    ),
    entries=("src/part.py",),
    parent=root,
    satisfies=(quick, safe),
)
