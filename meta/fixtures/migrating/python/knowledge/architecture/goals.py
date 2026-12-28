from .._meta import Constraint, Goal, Strategy
from .. import requirements

sell = Goal(summary="Sell goods to shoppers", text="Revenue comes from completed checkouts.")
one_currency = Constraint(
    summary="Prices are in one currency",
    because=(lambda: requirements.ordered,),
    why="A cart that priced two currencies could show no one total the shopper can pay.",
)
monolith = Strategy(
    summary="One deployable web application",
    because=(sell, one_currency, lambda: requirements.searches_miss, lambda: requirements.one_minute, lambda: requirements.ordered),
    why="One deployable serves every page from the same catalogue, so no page waits on another service.",
)
