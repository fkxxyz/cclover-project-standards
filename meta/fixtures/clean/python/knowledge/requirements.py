from ._meta import Agent, Circumstance, Criterion, Fact, Feature, Problem, Quality, QualityKind, Situation, Story, User
from .architecture import goals

abandoned = Problem(summary="Shoppers leave when paying takes more than one page")
changeable = Quality(summary="The shop stays quick and tidy to change", kind=QualityKind.MAINT)
fast = Quality(summary="A page answers quickly", kind=QualityKind.PERF, target="95% of pages under 300 ms", refines=changeable)
shopper = User(summary="A person buying from a phone")
assistant = Agent(
    summary="An assistant automating cart checks for the shopper",
    acts_for=shopper,
    excludes=("Submitting payments without confirmation",),
)
one_hand = Circumstance(summary="The shopper holds the phone in one hand", user=shopper)
stateless = Circumstance(summary="The assistant keeps no memory between sessions", agent=assistant)
leaving = Situation(summary="The shopper has chosen goods and is about to leave the site")
slow_kills = Fact(summary="Every extra second of waiting loses buyers")
one_line = Fact(summary="The history is read one line per commit")
unnamed_unread = Fact(summary="A document no object names is never read")
buying = Feature(summary="Buying what is in the cart", serves=(lambda: goals.sell,), qualities=(fast,), excludes=("Gift wrapping",))
paying = Feature(summary="Paying for the cart", parent=buying)
tidy = Quality(
    summary="The history says what each change did",
    kind=QualityKind.MAINT,
    target="Every commit message is one line in English",
    refines=changeable,
)
checkout = Story(
    summary="Pay for the cart in one page",
    of=paying,
    user=shopper,
    situation=leaving,
    want="Pay without creating an account",
    so_that="Leaving costs nothing more than the goods",
)
emptied = Criterion(summary="A paid cart is empty", of=checkout, tests=("tests/test_checkout.py::test_paid_cart_is_emptied",))
thumb = Criterion(summary="Every button is reachable with the thumb", of=checkout, manual="A person pays on a phone with one hand")
one_total = Criterion(summary="A cart total shows in one currency", of=checkout, manual="Put two prices in the cart and read the total")
check_cart = Story(
    summary="Inspect cart totals in JSON",
    of=buying,
    agent=assistant,
    want="Read cart totals as structured JSON",
    so_that="The shopper gets verified totals before paying",
)
cart_json = Criterion(summary="The cart command prints totals as JSON", of=check_cart, manual="Run the cart command with `--json`")
view_order = Story(
    summary="Check order status from CLI or page",
    of=buying,
    user=shopper,
    agent=assistant,
    want="See current order status",
    so_that="Either the shopper or the assistant can verify delivery",
)
order_status = Criterion(summary="Order status shows current state", of=view_order, manual="Open the order page or run `order status`")
