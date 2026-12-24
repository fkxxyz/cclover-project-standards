"""Uses what it names, and nothing this text names: import shop.ghost"""

import importlib

from . import pricing
from .sub.deep import (
    thing,  # a comment (with a bracket)
    other,
)
from shop.sub import extra

# import shop.ghost
EXAMPLE = """
import shop.ghost
"""


def load():
    import shop.lazy

    return importlib.import_module("shop.plugin")
