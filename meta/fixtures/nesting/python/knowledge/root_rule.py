from ._meta import Concept
from .views import quick

shared_rule = Concept(
    summary="Every part reads its file once",
    rule="Every part reads src/part.py once before it answers.",
    because=(quick,),
)
