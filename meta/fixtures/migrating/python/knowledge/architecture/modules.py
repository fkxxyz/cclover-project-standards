from .._meta import Concept, Debt, Decision, Evidence, Node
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
web = Directory(summary="Serves pages to shoppers", directory="src/web", entries=("src/web/app.py",), because=(server_side, cache), satisfies=(lambda: requirements.order,))
shopper = Customer(summary="A person who buys", uses=(web,))
cart = Directory(summary="Keeps a shopper's cart", directory="src/web", parent=web)
store = Directory(summary="Keeps the catalogue", directory="src/store", entries=("src/store/catalogue.py",), because=(cache,), satisfies=(lambda: requirements.fast,))
host = Node(summary="The machine that runs the application", runs=(web,))
migration_debt = Debt(summary="Migrate legacy arc42 prose to knowledge objects", concerns=(web,))
