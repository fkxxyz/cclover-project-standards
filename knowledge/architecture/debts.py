from .._meta import Debt
from . import modules

checks_outlive_timeout = Debt(
    summary="In Python a timed-out check keeps running on a worker thread until exit, and in Node only async checks time out because synchronous JS blocks the event loop.",
    concerns=(modules.checks, modules.typescript),
    text=("Worth paying with subprocess isolation when a check that hangs holds a resource or delays the briefing.",),
)
typescript_unsplit = Debt(
    summary="The TypeScript meta-code is still one file, unlike the layers the Python meta-code has.",
    concerns=(modules.typescript,),
    text=("Worth paying now, as the second slice of `decisions.layered_meta`.",),
)
