from .._meta import Anchor, Document
from . import facts

hand = Document(summary="A hand-written rule", path="HAND.md", when=facts.changing, because=facts.manual_docs)
the_rule = Anchor(summary="The rule holds everywhere", file="HAND.md")
