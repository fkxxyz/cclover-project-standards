from .._meta import Constraint
from ..requirements import one_total

rule_10 = Constraint(
    summary='Rule 10 keeps the checkout page within its measured response budget of 11 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_11 = Constraint(
    summary='Rule 11 keeps the checkout page within its measured response budget of 12 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_12 = Constraint(
    summary='Rule 12 keeps the checkout page within its measured response budget of 13 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_13 = Constraint(
    summary='Rule 13 keeps the checkout page within its measured response budget of 14 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_14 = Constraint(
    summary='Rule 14 keeps the checkout page within its measured response budget of 15 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)
