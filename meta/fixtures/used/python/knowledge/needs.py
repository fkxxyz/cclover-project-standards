from ._meta import Criterion, Feature, Goal, Situation, Story, User

steady = Goal(summary="The shop keeps selling")
keeper = User(summary="A shopkeeper")
selling = Feature(summary="Selling stock", serves=(steady,))
sell = Story(summary="Sell an item", of=selling, user=keeper, want="Sell", so_that="Money comes in")
sold = Criterion(
    summary="A sale is recorded",
    of=sell,
    tests=("tests/test_shop.py::test_price", "checks/smoke.py::smoke"),
)
busy = Situation(summary="An agent is about to sell.")
