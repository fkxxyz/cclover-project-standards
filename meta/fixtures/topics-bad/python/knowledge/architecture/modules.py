from .._meta import Debt, Decision, Evidence, Node, Rejected, Scenario
from ..types import Customer, Directory, Practice
from .. import requirements
from .goals import monolith, sell, shopper

latency = Evidence(summary="A page renders in 120 ms on one core", material="docs/measure.md")
server_side = Decision(
    summary="Pages are rendered on the server",
    because=(latency, monolith, lambda: requirements.slow_kills, lambda: requirements.fast),
    why="Rendering in the browser waits on each shopper's device, so pages would miss their 300 ms target.",
    options=(
        Rejected(
            "render in the browser",
            why="The browser waits for scripts before the page shows, and every extra second loses buyers.",
            see=latency,
        ),
        Rejected(
            "static HTML files",
            why="Cart totals must reflect live stock on each load.",
            see=latency,
        ),
    ),
)
cache = Practice(
    summary="Reads go through a cache",
    rule="A module reads the catalogue only through the cache.",
    because=(lambda: requirements.fast,),
    why="Without the cache every page reads the catalogue, and a page would miss its 300 ms target.",
)
store = Directory(summary="Keeps the catalogue", directory="src/store", entries=("src/store/catalogue.py",), because=(cache,), satisfies=(lambda: requirements.fast, lambda: requirements.buying, lambda: requirements.tidy))
stock = Directory(summary="Counts what is on the shelves", directory="src/store", parent=store)
web = Directory(
    summary="Serves pages to shoppers",
    directory="src/web",
    entries=("src/web/app.py",),
    depends_on=(store,),
    because=(server_side, cache),
    satisfies=(lambda: requirements.checkout,),
)
cart = Directory(summary="Keeps a shopper's cart", directory="src/web", parent=web, satisfies=(lambda: requirements.check_cart, lambda: requirements.view_order))
web_customer = Customer(summary="A customer of the web application", uses=(web,))
price = Directory(summary="Prices a cart", directory="src/web", parent=cart, depends_on=(stock,))
pay = Scenario(summary="A shopper pays", involves=(shopper, web, store), serves=(lambda: requirements.emptied,))
host = Node(summary="The machine that runs the application", runs=(web,))
slow_start = Debt(summary="The catalogue loads on every start", concerns=(store,))
