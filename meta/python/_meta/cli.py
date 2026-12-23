"""The commands, the loading of a project's package, and `main`."""

import importlib
import io
import os
import pkgutil
import subprocess
import sys
import traceback
from collections import deque
from pathlib import Path
from typing import cast

from .checks.evaluate import evaluate
from .core.files import relative_path
from .core.model import classes, estimate_tokens
from .core.runtime import META, PACKAGE, ROOT, Project, activate
from .graph import Graph
from .schema.architecture import Module
from .schema.documents import (
    GOVERNANCE_CLASSES,
    Generated,
    Guide,
    guide_name,
    unprintable,
)
from .schema.governance import GovernanceKind
from .schema.requirements import Premise
from .views.areas import (
    NAMELESS,
    area_view,
    group_by_class,
    object_line,
    over_budget,
    where_for,
)
from .views.briefing import first_layer, health
from .views.inspect import describe_types, show
from .views.queries import chain_tree, governance_view, requirement_tree


def import_error(exc: BaseException) -> str:
    where = ""
    if isinstance(exc, SyntaxError) and exc.filename:
        where = f"{relative_path(exc.filename)}:{exc.lineno}: "
    else:
        meta = Path(__file__).resolve().parent
        for frame in reversed(traceback.extract_tb(exc.__traceback__)):
            if (
                not Path(frame.filename).resolve().is_relative_to(meta)
                and relative_path(frame.filename) != frame.filename
            ):
                where = f"{relative_path(frame.filename)}:{frame.lineno}: "
                break
    return f"IMPORT ERROR, fix this first\n{where}{type(exc).__name__}: {exc}"


def load(package: str):
    pkg = importlib.import_module(package)
    for info in pkgutil.walk_packages(pkg.__path__, package + "."):
        ours = info.name == META or info.name.startswith(META + ".")
        if not ours and info.name.rsplit(".", 1)[-1] != "__main__":
            importlib.import_module(info.name)
    project = getattr(pkg, "project", None)
    if not isinstance(project, Project):
        raise RuntimeError(f"{package}/__init__.py defines no `project = Project(...)`")
    graph = Graph(package)
    activate(graph, project)
    return graph, project


def _standards_dir() -> Path | None:
    """The installed standards skill, whose guides every project reads at the moments of a task, or None.

    `CCLOVER_STANDARDS`, when set, names it and nothing else is tried, so a test can pin the answer.
    """
    named = os.environ.get("CCLOVER_STANDARDS")
    homes = (
        [Path(named)]
        if named is not None
        else [
            Path.home() / agent / "skills" / "cclover-project-standards"
            for agent in (".agents", ".claude")
        ]
    )
    return next(
        (
            home
            for home in homes
            if (home / "knowledge" / "__main__.py").is_file()
            and home.resolve() != ROOT.resolve()
        ),
        None,
    )


_COMMANDS: dict = {}


def _command(usage: str, does: str, arity: tuple = (0, 0)):
    """Registers a command: its usage, what it does in one sentence, and how many arguments it takes, beside its code."""

    def register(fn):
        _COMMANDS[usage.split()[0] if usage else ""] = (usage, does, arity, fn)
        return fn

    return register


def _help() -> str:
    return "\n".join(
        f"{usage or '(none)'}: {does}" for usage, does, _, _ in _COMMANDS.values()
    )


@_command(
    "",
    "Prints the first layer: goals and standards in full, the areas, how to ask further, the size against the budget, and the health line.",
)
def _briefing(graph, project, args):
    layer = first_layer(graph, project)
    size = estimate_tokens(layer)
    found, warned = evaluate(graph, project, project.check_timeout, size)
    print(
        f"{layer}\n\n## Size\nfirst layer: {size} of {project.budget} tokens\n\n## Health\n{health(found, warned)}"
    )


@_command(
    "check",
    "Lists every failure and then every warning, and exits non-zero when anything fails.",
)
def _check(graph, project, args):
    found, warned = evaluate(
        graph, project, None, estimate_tokens(first_layer(graph, project))
    )
    lines = [f"{subject}: {problem}" for subject, problem in found]
    lines += [f"warning: {subject}: {note}" for subject, note in warned]
    print("\n".join(lines) if lines else "clean")
    raise SystemExit(1 if found else 0)


@_command(
    "types",
    "Lists every class in effect with its question, arc42 chapter, flags and parameters.",
)
def _types(graph, project, args):
    print(describe_types())


@_command(
    "render",
    "Writes every rendered file whose content differs from its objects, and names them.",
)
def _render(graph, project, args):
    written = []
    generated = [o for o in graph.objs if isinstance(o, Generated)]
    for obj in generated:
        _refuse_unprintable(project, obj.path, obj)
    for obj in generated:
        text, file = obj.render(), ROOT / obj.path
        if not file.exists() or file.read_text(encoding="utf-8") != text:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(text, encoding="utf-8")
            written.append(obj.path)
    print(
        "\n".join(f"wrote {p}" for p in written)
        if written
        else "every rendered file is current"
    )


def _refuse_unprintable(project, what: str, whole) -> None:
    broken = unprintable(whole)
    if broken:
        raise SystemExit(
            f"{what} cannot be printed, run `{project.command} check`: {broken[0]}"
        )


@_command(
    "guide <name>",
    "Prints a guide as Markdown, named by the last part of its object's name.",
    (1, 1),
)
def _guide(graph, project, args):
    guides = sorted((o for o in graph.objs if isinstance(o, Guide)), key=guide_name)
    hits = [g for g in guides if guide_name(g) == args[0]]
    if len(hits) == 1:
        _refuse_unprintable(project, f"guide {args[0]}", hits[0])
        print(hits[0].markdown(), end="")
        return
    own = ", ".join(map(guide_name, guides)) or "none"
    standards = _standards_dir()
    if standards is None:
        raise SystemExit(
            f"no guide {args[0]}; guides: {own}; the standards skill's guides were not found: install it under "
            f"~/.agents/skills or ~/.claude/skills, or set CCLOVER_STANDARDS to its directory"
        )
    found = subprocess.run(
        [sys.executable, "-m", "knowledge", "guide", args[0]],
        cwd=standards,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if found.returncode == 0:
        print(found.stdout, end="")
        return
    theirs = found.stderr.strip().rpartition("guides: ")[2] or "none"
    raise SystemExit(
        f"no guide {args[0]}; guides: {own}; standards skill guides: {theirs}"
    )


@_command(
    "requirements [situation]",
    "Prints the features, their stories and the stories' criteria, each tagged with how it is verified; given a situation, only the stories in it.",
    (0, 1),
)
def _requirements_command(graph, project, args):
    print("\n".join(requirement_tree(graph, graph.find(args[0]) if args else None)))


@_command(
    "governance [kind]",
    "Prints repository governance: standards, placements, automated rules and managed files; given a kind (`layout`, `workflow`, `knowledge`), only that pillar.",
    (0, 1),
)
def _governance_command(graph, project, args):
    kind = None
    if args:
        by_val = {k.value: k for k in GovernanceKind}
        if args[0] not in by_val:
            raise SystemExit(
                f"unknown governance kind {args[0]}; kinds: {', '.join(by_val)}"
            )
        kind = by_val[args[0]]
    print("\n".join(governance_view(graph, project, kind)))


@_command(
    "area <module|system>",
    "Prints what a module depends on and what uses it, its parts, and every object belonging to it; `system` prints architectural objects that touch no module.",
    (1, 1),
)
def _area_command(graph, project, args):
    if args[0] == "system":
        members = [
            o
            for o in graph.objs
            if not graph.areas(o) and not isinstance(o, (Premise, *GOVERNANCE_CLASSES))
        ]
        heading = f"## Area {NAMELESS}"
    else:
        area = graph.find(args[0])
        if not isinstance(area, Module):
            raise SystemExit(f"not a module: {args[0]}")
        members, heading = area_view(graph, area)
    print("\n".join(group_by_class(graph, members, heading)))


@_command(
    "where <path>",
    "Names the module that owns a file and prints its area with each object's binding lines, which is what binds a change to the file.",
    (1, 1),
)
def _where(graph, project, args):
    path = relative_path(args[0]).removeprefix("./").rstrip("/")
    claims = [(m.owns(path), m) for m in graph.objs if isinstance(m, Module)]
    score, part = max(claims, key=lambda c: c[0], default=(0, None))
    if not score or part is None:
        raise SystemExit(f"no module owns {path}")
    body, weighed, within = where_for(graph, part)
    printed = (
        f"{path} belongs to {graph.name_of[part]}"
        + (f", part of {within}" if within else "")
        + f"\n{body}"
    )
    print("\n".join([printed] + over_budget(printed, weighed, project.where_budget)))


@_command(
    "show <name>",
    "Prints every field, relation and dependent count of one object in full.",
    (1, 1),
)
def _show_command(graph, project, args):
    print("\n".join(show(graph, graph.find(args[0]))))


@_command("list <class>", "Prints every object of a class, one line each.", (1, 1))
def _list(graph, project, args):
    cls = next((c for c in classes() if c.__name__ == args[0]), None)
    if cls is None:
        raise SystemExit(
            f"no class {args[0]}; classes: {', '.join(sorted(c.__name__ for c in classes()))}"
        )
    print(
        "\n".join(
            [f"## {cls.__name__}"]
            + [object_line(graph, o) for o in graph.objs if isinstance(o, cls)]
        )
    )


@_command(
    "dependents <name>",
    "Prints everything resting on an object, directly or not, each with its distance, for judging a change to a premise.",
    (1, 1),
)
def _dependents(graph, project, args):
    start = graph.find(args[0])
    seen, queue, out = (
        {start},
        deque([(start, 0)]),
        [f"## Dependents of {graph.name_of[start]}"],
    )
    while queue:
        obj, distance = queue.popleft()
        for dep in sorted(graph.inn[obj], key=graph.name_of.__getitem__):
            if dep not in seen:
                seen.add(dep)
                queue.append((dep, distance + 1))
                out.append(f"{distance + 1} {object_line(graph, dep)}")
    print("\n".join(out))


@_command(
    "chain <name> [depth]",
    "Prints what rests on an object as a tree, through the fields that link them, three levels deep by default.",
    (1, 2),
)
def _chain_command(graph, project, args):
    if len(args) == 2 and not args[1].isdecimal():
        raise SystemExit(f"invalid depth: {args[1]}")
    print(
        "\n".join(
            chain_tree(
                graph, graph.find(args[0]), int(args[1]) if len(args) == 2 else 3
            )
        )
    )


@_command("help", "Describes every command.")
def _help_command(graph, project, args):
    print(_help())


def main(argv=None):
    cast(io.TextIOWrapper, sys.stdout).reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    command, args = (argv[0] if argv else ""), argv[1:]
    usage, _, (least, most), run = _COMMANDS.get(command, ("", "", (-1, -1), None))
    if run is None or not least <= len(args) <= most:
        raise SystemExit(f"unknown command or arguments; the commands are:\n{_help()}")
    try:
        graph, project = load(PACKAGE)
    except Exception as exc:
        print(import_error(exc))
        raise SystemExit(1)
    run(graph, project, args)
