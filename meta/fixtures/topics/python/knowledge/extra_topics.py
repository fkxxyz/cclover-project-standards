from ._meta import Topic
from . import requirements

shared = Topic(
    summary="The second concern named shared, read when checking that colliding short names stay distinct.",
    holds=(requirements.tidy,),
)
