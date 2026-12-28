from .._meta import Constraint, Goal, Strategy, Term
from .. import requirements
from ..types import Customer

sell = Goal(
    summary="Sell goods to shoppers",
    text="Revenue comes from completed checkouts.",
    solves=(lambda: requirements.abandoned,),
    metrics=("Nine in ten carts that reach payment are paid",),
)
one_currency = Constraint(
    summary="Prices are in one currency",
    because=(lambda: requirements.one_total,),
    why="A cart that priced two currencies could show no one total the shopper can pay.",
)
shopper = Customer(summary="A person who buys")
monolith = Strategy(
    summary="One deployable web application",
    because=(sell, one_currency, lambda: requirements.fast),
    why="One deployable serves every page from memory, so each page answers within its 300 ms target.",
)
terms = Term(summary="Cart: the goods a shopper has chosen and not yet paid for")
