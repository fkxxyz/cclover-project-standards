from .._meta import Constraint, Goal, Standard, Strategy
from .. import requirements

sell = Goal(summary="Sell goods to shoppers", text="Revenue comes from completed checkouts.")
one_currency = Constraint(summary="Prices are in one currency", because=(sell,))
monolith = Strategy(
    summary="One deployable web application",
    because=(sell, one_currency, lambda: requirements.searches_miss, lambda: requirements.one_minute),
)
commit_rule = Standard(
    summary="Commits", rule="A commit message is one line in English.", because=(lambda: requirements.one_line,)
)
