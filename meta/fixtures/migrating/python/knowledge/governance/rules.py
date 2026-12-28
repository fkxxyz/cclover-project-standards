from .._meta import Document, EveryFileIsDocument, EveryPathHasPart, EveryTestIsReferenced
from .. import requirements
from ..architecture.modules import migration_debt, server_side

guide = Document(
    summary="How the shop is operated",
    path="docs/guide.md",
    when="before starting the application",
    because=server_side,
)
every_doc = EveryFileIsDocument(
    summary="Every file under docs is named by an object",
    glob="docs/*.md",
    because=(lambda: requirements.searches_miss, lambda: requirements.ordered),
)
every_test = EveryTestIsReferenced(
    summary="Every test file is named by a claim",
    glob="tests/**/test_*.py",
    unmigrated=("tests/legacy",),
    because=(lambda: requirements.searches_miss, lambda: requirements.ordered),
)
runtime = Document(
    summary="How the parts interact",
    path="docs/runtime",
    when="before changing a flow",
    because=migration_debt,
    unmigrated=(6,),
)
debts = Document(
    summary="The known costs",
    path="docs/debts.md",
    when="before choosing work",
    because=migration_debt,
    unmigrated=(11,),
)
glossary = Document(
    summary="What the words mean",
    path="docs/glossary.md",
    when="meeting an unknown word",
    because=migration_debt,
    unmigrated=(12,),
)
every_path = EveryPathHasPart(
    summary="Every top-level path belongs to a module",
    exclude=("docs/**", "knowledge/**", "src/**", "tests/**"),
    because=(lambda: requirements.searches_miss, lambda: requirements.ordered),
)
