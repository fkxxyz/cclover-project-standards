"""The graph of a package's objects: their names, references and home modules, and the queries over them."""

import dataclasses
from pathlib import Path

from .core.imports import code_files, imported
from .core.model import TRACE, KnowledgeObject, relations_of
from .core.files import project_files
from .core.runtime import PACKAGE, ROOT, LoadedGraph, caching, created, scanned
from .schema.architecture import Module, above, root_of
from .schema.documents import GOVERNANCE_CLASSES, Guide, Page
from .schema.requirements import Criterion, Premise, Story


def _links(value, relation):
    """Every (relation, object) a field's value holds. Inside an element, each of its fields carries its own relation."""
    if isinstance(value, KnowledgeObject):
        yield relation, value
    elif callable(value) and not isinstance(value, type):
        yield from _links(value(), relation)
    elif dataclasses.is_dataclass(value) and not isinstance(value, type):
        own = relations_of(type(value))
        for f in dataclasses.fields(value):
            yield from _links(getattr(value, f.name), own.get(f.name))
    elif isinstance(value, (list, tuple, set, frozenset)):
        for item in value:
            yield from _links(item, relation)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _links(item, relation)


class Graph(LoadedGraph):
    def __init__(self, bound: dict, entry_file: str):
        """`bound` gives each object the names it is bound to; `entry_file` is the knowledge package's own file."""
        self.naming: list[tuple[str, str]] = []
        self.name_of: dict = {}
        for obj in created():
            names = sorted(bound.get(obj, []))
            if len(names) == 1:
                self.name_of[obj] = names[0]
                continue
            self.name_of[obj] = (
                f"<unnamed {type(obj).__name__}: {obj.summary[:30]}>"
                if not names
                else names[0]
            )
            self.naming.append(
                (
                    self.name_of[obj],
                    (
                        "bound to no name in the package"
                        if not names
                        else f"bound to several names: {', '.join(names)}"
                    ),
                )
            )
        self.naming.sort()
        self.objs = sorted(
            self.name_of, key=lambda o: (o not in bound, self.name_of[o])
        )
        self.edges: dict = {}  # object -> [(field, relation, target)]
        for o in self.objs:
            declared, links = relations_of(type(o)), []
            for k, v in vars(o).items():
                if k.startswith("_"):
                    continue
                try:
                    found = [
                        (k, r, t)
                        for r, t in _links(v, declared.get(k))
                        if t in self.name_of
                    ]
                except Exception as exc:
                    self.naming.append(
                        (
                            self.name_of[o],
                            f"{k}: a reference does not resolve: {type(exc).__name__}: {exc}",
                        )
                    )
                    continue
                if any(r is None for _, r, _ in found):
                    self.naming.append(
                        (
                            self.name_of[o],
                            f"{k}: holds objects, but {type(o).__name__} declares no relation for it in `relations`",
                        )
                    )
                links += found
            self.edges[o] = links
        self.out = {
            o: list(dict.fromkeys(t for _, _, t in self.edges[o])) for o in self.objs
        }
        self.inn = {o: [] for o in self.objs}
        self.near = {
            o: set() for o in self.objs
        }  # linked by any relation but a trace, either way
        for o in self.objs:
            for r in self.out[o]:
                self.inn[r].append(o)
            for _, relation, r in self.edges[o]:
                if relation is not TRACE:
                    self.near[o].add(r)
                    self.near[r].add(o)
        self.modules = [o for o in self.objs if isinstance(o, Module)]
        self._owners: dict = {}  # memoized queries: the graph is fixed once built
        self._touching: dict = {}
        self._members: dict = {}
        self.home = self._homes(entry_file)

    def _homes(self, entry_file: str) -> dict:
        """The module owning the file each object is defined in. The module owning the package itself is no object's
        home: knowledge about the system is not part of the module that holds the knowledge.
        """

        def of_file(file):
            try:
                return self.owner(Path(file).resolve().relative_to(ROOT).as_posix())
            except Exception:
                return None

        root = of_file(entry_file)
        homes = {}
        for o in self.objs:
            if not isinstance(o, Module):
                module = of_file(o.defined_in())
                if module is not None and module is not root:
                    homes[o] = module
        return homes

    def _reached(self) -> dict:
        """Every file in use: an entry with why it is one, any other with the file that loads it, found breadth first."""

        def walk():
            why: dict = {
                p: (None, "the knowledge package")
                for p in project_files()
                if p.startswith(PACKAGE.replace(".", "/") + "/")
            }
            for o in self.objs:
                how, paths = o.entry_files()
                for path in paths:
                    why.setdefault(path, (None, f"{how} {self.name_of[o]}"))
            queue = list(why)
            for path in queue:
                for target in imported(path):
                    if target not in why:
                        why[target] = (path, "")
                        queue.append(target)
            return why

        return scanned("reached", walk)

    def unused(self) -> list[str]:
        with caching():
            reached = self._reached()
            return [p for p in code_files() if p not in reached]

    def used_because(self, path: str, folded: bool = False) -> str | None:
        """How an entry reaches a code file, or that none does; None for a file whose use is not checked. `folded` keeps
        the first and the last file of the chain, with how many hops it has.
        """
        with caching():
            if path not in code_files():
                return None
            reached = self._reached()
        if path not in reached:
            return "used: no, nothing uses it"
        chain = [path]
        while (before := reached[chain[0]][0]) is not None:
            chain.insert(0, before)
        chain[0] = f"{chain[0]} ({reached[chain[0]][1]})"
        if folded and len(chain) > 2:
            return f"used: {chain[0]} > {chain[-1]} ({len(chain) - 1} hops)"
        return f"used: {' > '.join(chain)}"

    def owner(self, path: str) -> Module | None:
        if path not in self._owners:
            claims = [(m.owns(path), m) for m in self.modules]
            score, module = max(claims, key=lambda c: c[0], default=(0, None))
            self._owners[path] = module if score else None
        return self._owners[path]

    def guides_of(self, story: Story) -> list:
        """The guides and pages whose `serves` names the story or one of its criteria."""
        named = {story} | {
            o for o in self.inn[story] if isinstance(o, Criterion) and o.of is story
        }
        return [
            o
            for o in self.objs
            if isinstance(o, (Guide, Page))
            and any(f == "serves" and t in named for f, _, t in self.edges[o])
        ]

    def system_members(self) -> list:
        """The architectural objects that touch no module, which belong to the whole system."""
        return [
            o
            for o in self.objs
            if not self.areas(o) and not isinstance(o, (Premise, *GOVERNANCE_CLASSES))
        ]

    def touching(self, obj) -> list:
        """The modules an object belongs with: those linked to it by any relation but a trace, and the one owning its file."""
        if obj not in self._touching:
            self._touching[obj] = self._touched(obj)
        return self._touching[obj]

    def _touched(self, obj) -> list:
        near = sorted(
            (m for m in self.near[obj] if isinstance(m, Module)),
            key=self.name_of.__getitem__,
        )
        return near + ([self.home[obj]] if obj in self.home else [])

    def areas(self, obj) -> list[Module]:
        if isinstance(obj, Module):
            return [root_of(obj)]
        return sorted(
            {root_of(m) for m in self.touching(obj)}, key=self.name_of.__getitem__
        )

    def within(self, area: Module) -> set:
        """The module and every part below it, at any depth."""
        return {
            o
            for o in self.objs
            if isinstance(o, Module) and (o is area or area in above(o))
        }

    def members(self, area: Module) -> list:
        """What belongs to the module: its parts, and the objects that reference or are referenced by any of them."""
        if area not in self._members:
            self._members[area] = self._member_list(area)
        return self._members[area]

    def _member_list(self, area: Module) -> list:
        inside = self.within(area)

        def belongs(o) -> bool:
            if isinstance(o, Module):
                return o in inside
            return any(m in inside for m in self.touching(o))

        return [o for o in self.objs if belongs(o)]

    def matches(self, name: str):
        hits = [o for o in self.objs if self.name_of[o] == name] or [
            o for o in self.objs if self.name_of[o].endswith("." + name)
        ]
        if not hits:
            hits = [
                o
                for o in self.objs
                if name in o.summary
                or isinstance(getattr(o, "rule", None), str)
                and name in o.rule
                or any(name in line for line in o.binding())
            ]
        return hits

    def find(self, name: str):
        hits = self.matches(name)
        if len(hits) != 1:
            raise SystemExit(
                f"{'no object' if not hits else 'ambiguous name'}: {name}"
                + (f" ({', '.join(self.name_of[o] for o in hits)})" if hits else "")
            )
        return hits[0]
