/** The shape of the graph: names, module dependencies, cycles, joins and unattached objects. */

import { KnowledgeObject, resolve } from "../core/model.ts";
import { runnerCommand } from "../core/runtime.ts";
import { cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { Module, above } from "../schema/architecture.ts";
import { JOINS, classNames, matchesSide } from "../schema/joins.ts";
import { Premise } from "../schema/requirements.ts";

/** What loading found: names that are missing or doubled, and references that do not resolve. */
export function namingProblems(graph: Graph): Array<[string, string]> {
  return [...graph.naming];
}

const SEQUENCE = /(?<!\d)_\d{1,2}$/;

/** A module or package segment of an object's name ending in a sequence number, never its own name: one failure
 * line for each such segment with how many objects lie under it. */
export function sequenceProblems(graph: Graph): Array<[string, string]> {
  const names = graph.objs.map((obj) => {
    const name = graph.nameOf.get(obj)!;
    return [name, name.split(".")] as const;
  });
  const offending = new Map<string, string>();
  for (const [, parts] of names) {
    for (let i = 0; i < parts.length - 1; i++) {
      const segment = parts[i]!;
      if (SEQUENCE.test(segment)) offending.set(parts.slice(0, i + 1).join("."), segment);
    }
  }
  const cmd = runnerCommand();
  const found: Array<[string, string]> = [];
  for (const group of [...offending.keys()].sort(cmpStr)) {
    const segment = offending.get(group)!;
    const count = names.filter(([name]) => name === group || name.startsWith(group + ".")).length;
    const noun = count === 1 ? "object" : "objects";
    found.push([
      group,
      `name segment \`${segment}\` ends in a sequence number: ${count} ${noun} in it; rename it for what its members share; run \`${cmd} guide over_limit\``,
    ]);
  }
  return found;
}

/** Whether a failure is one of `sequenceProblems`. */
export function isSequenceProblem(problem: string): boolean {
  return problem.startsWith("name segment `") && problem.includes(" ends in a sequence number");
}

export function dependencyProblems(graph: Graph): Array<[string, string]> {
  const found: Array<[string, string]> = [];
  for (const mod of graph.objs) {
    if (!(mod instanceof Module)) continue;
    const name = graph.nameOf.get(mod)!;
    const up = above(mod);
    const deps = mod.depends_on.map(resolve);
    for (const dep of deps) {
      if (!(dep instanceof Module)) continue;
      const theirs = [dep, ...above(dep)];
      if (dep === mod || up.includes(dep) || theirs.includes(mod)) {
        found.push([name, `depends on ${graph.nameOf.get(dep)}, which contains it or is contained by it`]);
        continue;
      }
      const common = up.find((x) => theirs.includes(x));
      if (!common) continue;
      const mineAll: Module[] = [mod, ...up];
      const mine: Module[] = mineAll.slice(0, mineAll.indexOf(common));
      const wide: Module[] = theirs.slice(0, theirs.indexOf(common));
      const lifted: Module = mine[mine.length - 1]!;
      const target: Module = wide[wide.length - 1]!;
      const liftedDeps = lifted.depends_on.map(resolve);
      if ((lifted !== mod || target !== dep) && !liftedDeps.includes(target)) {
        found.push([
          name,
          `depends on ${graph.nameOf.get(dep)}, so ${graph.nameOf.get(lifted)} must depend on ${graph.nameOf.get(target)}: a dependency between parts shows one level up`,
        ]);
      }
    }
  }
  return found;
}

export function joinProblems(graph: Graph): Array<[string, string]> {
  const found: Array<[string, string]> = [];
  for (const obj of graph.objs) {
    for (const [fieldName, relation, target] of graph.edges.get(obj) ?? []) {
      if (!relation) continue;
      const pairs = JOINS.get(relation) ?? [];
      if (pairs.some(([s, t]) => matchesSide(obj, s) && matchesSide(target, t))) {
        continue;
      }
      const allowed = pairs.filter(([s]) => matchesSide(obj, s)).map(([, t]) => classNames(t));
      found.push([
        graph.nameOf.get(obj)!,
        `${fieldName}: holds ${graph.nameOf.get(target)}, a ${target.constructor.name}, which \`${relation.value}\` from a ${obj.constructor.name} ` +
          (allowed.length
            ? `cannot reach; it reaches only ${allowed.join("; ")}`
            : "cannot reach, since it starts from no such class"),
      ]);
    }
  }
  return found;
}

export function unattached(graph: Graph): Array<[string, string]> {
  const placed = (o: KnowledgeObject): boolean =>
    o instanceof Module || (o.constructor as typeof KnowledgeObject).anywhere || graph.home.has(o);

  const found: Array<[string, string]> = [];
  for (const obj of graph.objs) {
    if (obj instanceof Premise || placed(obj)) continue;
    const seen = new Set<KnowledgeObject>([obj]);
    const queue: KnowledgeObject[] = [obj];
    let hit = false;
    while (queue.length && !hit) {
      const cur = queue.pop()!;
      for (const o of graph.near.get(cur) ?? []) {
        if (!seen.has(o) && !(o instanceof Premise)) {
          seen.add(o);
          if (placed(o)) {
            hit = true;
            break;
          }
          queue.push(o);
        }
      }
    }
    if (!hit) {
      found.push([
        graph.nameOf.get(obj)!,
        "belongs to no module: no relation but a trace joins it, even through other objects, to a module or a system-wide object",
      ]);
    }
  }
  return found;
}

export function cycles(graph: Graph): Array<[string, string]> {
  const state = new Map<KnowledgeObject, number>();
  const stack: KnowledgeObject[] = [];
  const found = new Map<string, KnowledgeObject[]>();

  const visit = (obj: KnowledgeObject): void => {
    state.set(obj, 1);
    stack.push(obj);
    for (const ref of graph.out.get(obj) ?? []) {
      const refAcyclic = (ref.constructor as typeof KnowledgeObject).acyclic;
      if (refAcyclic && state.get(ref) === 1) {
        const idx = stack.indexOf(ref);
        const loop = stack.slice(idx);
        const key = [...new Set(loop)]
          .map((o) => graph.nameOf.get(o)!)
          .sort(cmpStr)
          .join("\0");
        found.set(key, [...loop, ref]);
      } else if (refAcyclic && !state.has(ref)) {
        visit(ref);
      }
    }
    stack.pop();
    state.set(obj, 2);
  };

  for (const obj of graph.objs) {
    if ((obj.constructor as typeof KnowledgeObject).acyclic && !state.has(obj)) {
      visit(obj);
    }
  }

  const out: Array<[string, string]> = [];
  for (const loop of found.values()) {
    out.push([graph.nameOf.get(loop[0]!)!, `cycle: ${loop.map((o) => graph.nameOf.get(o)).join(" -> ")}`]);
  }
  return out;
}
