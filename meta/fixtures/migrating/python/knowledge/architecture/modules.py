from .._meta import Concept, Debt, Decision, Document, Evidence, EveryFileIsDocument, EveryTestIsReferenced, Node
from ..types import Customer, Directory
from .. import requirements
from .goals import monolith, sell

latency = Evidence(summary="A page renders in 120 ms on one core", material="docs/measure.md")
server_side = Decision(
    summary="Pages are rendered on the server",
    because=(sell, latency, monolith),
    options=("render in the browser",),
)
cache = Concept(
    summary="Reads go through a cache",
    rule="A module reads the catalogue only through the cache.",
    because=(lambda: requirements.fast,),
)
web = Directory(summary="Serves pages to shoppers", directory="src/web", because=(server_side, cache))
shopper = Customer(summary="A person who buys", uses=(web,))
cart = Directory(summary="Keeps a shopper's cart", directory="src/web", parent=web)
store = Directory(summary="Keeps the catalogue", directory="src/store", because=(cache,))
host = Node(summary="The machine that runs the application", runs=(web,))
guide = Document(summary="How the shop is operated", path="docs/guide.md", when="before starting the application", because=server_side)
migration_debt = Debt(summary="Migrate legacy arc42 prose to knowledge objects", concerns=(web,))
every_doc = EveryFileIsDocument(
    summary="Every file under docs is named by an object",
    glob="docs/*.md",
    because=(lambda: requirements.searches_miss,),
    whitelist={"docs/measure.md": migration_debt},
)
every_test = EveryTestIsReferenced(
    summary="Every test file is named by a claim",
    glob="tests/**/test_*.py",
    unmigrated=("tests/legacy",),
    because=(lambda: requirements.searches_miss,),
)
runtime = Document(summary="How the parts interact", path="docs/runtime", when="before changing a flow", because=migration_debt, unmigrated=(6,))
debts = Document(summary="The known costs", path="docs/debts.md", when="before choosing work", because=migration_debt, unmigrated=(11,))
glossary = Document(summary="What the words mean", path="docs/glossary.md", when="meeting an unknown word", because=migration_debt, unmigrated=(12,))
