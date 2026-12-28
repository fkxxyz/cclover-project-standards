from ._meta import Concept
from .views import quick

part_rule = Concept(
    summary="The part answers quickly",
    rule="The part answers src/part.py queries from memory.",
    because=(quick,),
)
