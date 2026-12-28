from ._meta import Concept
from .views import fact

bare_rule = Concept(
    summary="The bare part logs",
    rule="The bare part logs src/bare.py.",
    because=(fact,),
    why="The log keeps a record the fact cannot.",
)
