from .._meta import Concept, Debt, Decision, Evidence, Node, Rejected
from ..types import Customer, Directory
from .. import requirements
from .goals import monolith

latency = Evidence(summary="A page renders in 120 ms on one core", material="docs/measure.md")
server_side = Decision(
    summary="Pages are rendered on the server",
    because=(latency, monolith, lambda: requirements.ordered),
    why="Rendering in the browser waits on each shopper's device, so the page would show later than the recorded 120 ms.",
    options=(
        Rejected(
            "render in the browser",
            why="The browser waits for scripts before the page shows, and the recorded 120 ms is lost.",
            see=latency,
        ),
    ),
)
cache = Concept(
    summary="Reads go through a cache",
    rule="A module reads the catalogue only through the cache.",
    because=(lambda: requirements.ordered,),
    why="Without the cache every page reads the catalogue, and a page would wait on the disk.",
)
web = Directory(summary="Serves pages to shoppers", directory="src/web", entries=("src/web/app.py",), because=(server_side, cache), satisfies=(lambda: requirements.order,))
shopper = Customer(summary="A person who buys", uses=(web,))
cart = Directory(summary="Keeps a shopper's cart", directory="src/web", parent=web)
store = Directory(summary="Keeps the catalogue", directory="src/store", entries=("src/store/catalogue.py",), because=(cache,), satisfies=(lambda: requirements.fast,))
host = Node(summary="The machine that runs the application", runs=(web,))
migration_debt = Debt(summary="Migrate legacy arc42 prose to knowledge objects", concerns=(web,))
