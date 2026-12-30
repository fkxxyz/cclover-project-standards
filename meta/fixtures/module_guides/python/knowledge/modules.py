from ._meta import (
    Actor,
    Concept,
    Constraint,
    Criterion,
    Debt,
    Decision,
    EveryLargeModuleHasGuide,
    EveryPathHasPart,
    Fact,
    Feature,
    Goal,
    GovernanceKind,
    Module,
    Node,
    Placement,
    Point,
    Problem,
    Quality,
    Rejected,
    Scenario,
    Section,
    Source,
    Standard,
    Step,
    Story,
    Strategy,
    Term,
    User,
)


class DirModule(Module):
    prefix: str

    def check(self):
        return []

    def owns(self, path: str) -> int:
        return len(self.prefix) if path.startswith(self.prefix) else 0


class ShopperActor(Actor):
    def check(self):
        return []


blind_search = Problem(summary="Sessions waste context searching large modules")
fast_lookup = Quality(summary="Lookup stays direct", target="Under two queries")
raw_data = Fact(summary="Static dump files hold generated rows only")
no_deps = Constraint(
    summary="Standard library only",
    because=(fast_lookup,),
)
goal = Goal(summary="Keep modules navigable", solves=(blind_search,))
buyer = User(summary="Shopper placing orders")
buying = Feature(summary="Checkout", serves=(goal,))
checkout_story = Story(
    summary="Buy items",
    of=buying,
    user=buyer,
    want="Complete checkout reliably",
    so_that="Orders finish without manual steps",
)
served = Criterion(
    summary="Checkout completes cleanly",
    of=checkout_story,
    manual="Run checkout flow",
)
workflow_std = Standard(
    summary="Read guide first",
    rule="Open the module guide before searching files.",
    because=(fast_lookup,),
    kind=GovernanceKind.WORKFLOW,
)
src_layout = Placement(
    summary="Source code lives under src/",
    path="src/",
    because=(fast_lookup,),
)
shopper = ShopperActor(summary="Shopper")
strategy = Strategy(
    summary="Index module code in module views",
    because=(goal, no_deps, fast_lookup),
)
pure_helpers = Concept(
    summary="Keep helpers pure",
    rule="Checkout helpers take inputs and return values without global state.",
    because=(fast_lookup,),
)
shop = DirModule(
    summary="Checkout implementation and helpers",
    prefix="src/shop/",
    because=(pure_helpers, strategy),
    satisfies=(fast_lookup, checkout_story),
    entries=("src/shop/**",),
)
dump = DirModule(
    summary="Static dump files",
    prefix="src/dump/",
    satisfies=(checkout_story,),
)
dump_is_data = Decision(
    summary="Static dump needs no developer guide",
    because=(raw_data, served),
    options=(
        Rejected(
            "Writing a guide indexing each dump row",
            why="Uniform data files carry no code flow to document.",
        ),
    ),
)
checkout_flow = Scenario(
    summary="Shopper checks out a cart",
    involves=(shopper, shop),
    serves=(served,),
)
server = Node(summary="App server", runs=(shop,))
split_shop = Debt(summary="Split helpers by concern", concerns=(shop,))
cart_term = Term(summary="Cart: items selected for one checkout")

shop_flow = Section(
    summary="How checkout runs",
    of=shop,
    items=(
        Step(
            "Build cart and validate totals.",
            how="Entry constructs the cart before running helpers.",
            see=Source("src/shop/entry.py", symbol="Cart"),
        ),
        Source("src/shop/entry.py", "Checkout entry point", symbol="checkout"),
        Source("src/shop/helpers/", "Pure helper modules for checkout"),
    ),
)
shop_pitfalls = Section(
    summary="Editing pitfalls",
    of=shop,
    opens="you change checkout helpers or totals",
    items=(
        Point(
            "Keep helpers pure.",
            why="Entry replays checkout during retries.",
            see=Source("src/shop/entry.py", symbol="checkout"),
        ),
    ),
)

paths_guarded = EveryPathHasPart(
    summary="Top-level paths belong to a module",
    exclude=("knowledge/**",),
)
large_modules = EveryLargeModuleHasGuide(
    summary="Modules over 5 files carry a code-checked guide",
    max_files=5,
    whitelist={"modules.dump": dump_is_data},
)
