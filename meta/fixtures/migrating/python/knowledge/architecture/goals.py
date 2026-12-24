from .._meta import Constraint, Goal, Strategy
from .. import requirements

sell = Goal(summary="Sell goods to shoppers", text="Revenue comes from completed checkouts.")
one_currency = Constraint(summary="Prices are in one currency", because=(sell,))
monolith = Strategy(
    summary="One deployable web application",
    because=(sell, one_currency, lambda: requirements.searches_miss, lambda: requirements.one_minute, lambda: requirements.order),
)
