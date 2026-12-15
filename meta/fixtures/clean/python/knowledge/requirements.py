from ._meta import Circumstance, Criterion, Fact, Feature, Problem, Quality, QualityKind, Situation, Story, User
from .architecture import goals

abandoned = Problem(summary="Shoppers leave when paying takes more than one page")
fast = Quality(summary="A page answers quickly", kind=QualityKind.PERF, target="95% of pages under 300 ms")
shopper = User(summary="A person buying from a phone")
one_hand = Circumstance(summary="The shopper holds the phone in one hand", user=shopper)
leaving = Situation(summary="The shopper has chosen goods and is about to leave the site")
slow_kills = Fact(summary="Every extra second of waiting loses buyers")
one_line = Fact(summary="The history is read one line per commit")
unnamed_unread = Fact(summary="A document no object names is never read")
buying = Feature(summary="Buying what is in the cart", serves=(lambda: goals.sell,), qualities=(fast,), excludes=("Gift wrapping",))
paying = Feature(summary="Paying for the cart", parent=buying)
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
