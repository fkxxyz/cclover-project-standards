from .._meta import Constraint
from ..requirements import one_total

rule_05 = Constraint(
    summary='Rule 05 keeps the checkout page within its measured response budget of 6 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_06 = Constraint(
    summary='Rule 06 keeps the checkout page within its measured response budget of 7 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_07 = Constraint(
    summary='Rule 07 keeps the checkout page within its measured response budget of 8 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_08 = Constraint(
    summary='Rule 08 keeps the checkout page within its measured response budget of 9 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_09 = Constraint(
    summary='Rule 09 keeps the checkout page within its measured response budget of 10 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)
