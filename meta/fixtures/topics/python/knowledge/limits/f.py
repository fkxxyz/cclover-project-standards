from .._meta import Constraint
from ..requirements import one_total

rule_25 = Constraint(
    summary='Rule 25 keeps the checkout page within its measured response budget of 26 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_26 = Constraint(
    summary='Rule 26 keeps the checkout page within its measured response budget of 27 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_27 = Constraint(
    summary='Rule 27 keeps the checkout page within its measured response budget of 28 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_28 = Constraint(
    summary='Rule 28 keeps the checkout page within its measured response budget of 29 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_29 = Constraint(
    summary='Rule 29 keeps the checkout page within its measured response budget of 30 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)
