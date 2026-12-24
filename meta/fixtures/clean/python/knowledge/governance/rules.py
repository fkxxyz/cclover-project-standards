from .._meta import Document, EveryFileIsDocument
from .. import requirements
from ..architecture.modules import server_side

guide = Document(
    summary="How to run the shop",
    path="docs/guide.md",
    when="before starting the application",
    because=server_side,
)
every_doc = EveryFileIsDocument(
    summary="Every file under docs is named by an object",
    glob="docs/*.md",
    because=(lambda: requirements.unnamed_unread, lambda: requirements.checkout),
)
