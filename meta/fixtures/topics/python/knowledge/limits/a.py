from .._meta import Constraint
from ..requirements import one_total

rule_00 = Constraint(
    summary='Rule 00 keeps the checkout page within its measured response budget of 1 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_01 = Constraint(
    summary='Rule 01 keeps the checkout page within its measured response budget of 2 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_02 = Constraint(
    summary='Rule 02 keeps the checkout page within its measured response budget of 3 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_03 = Constraint(
    summary='Rule 03 keeps the checkout page within its measured response budget of 4 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)

rule_04 = Constraint(
    summary='Rule 04 keeps the checkout page within its measured response budget of 5 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session',
    because=(one_total,),
    why="Without this limit the cart total could show a price the shopper cannot pay.",
)
