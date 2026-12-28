from ._meta import Concept
from .views import fast

child_rule = Concept(
    summary="The child reads its file",
    rule="The child reads src/child.py once.",
    because=(fast,),
    why="A second read would slow the child page.",
)
