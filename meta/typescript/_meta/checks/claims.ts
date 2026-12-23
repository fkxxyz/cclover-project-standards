/** The claims: the requirement tree is whole, what is required is satisfied, and tests exist. */

import { KnowledgeObject, SATISFY, resolve } from "../core/model.ts";
import { Graph } from "../graph.ts";
import { Module, Scenario } from "../schema/architecture.ts";
import { Criterion, Feature, Goal, Quality, Story, checkTests } from "../schema/requirements.ts";

export function requirementProblems(graph: Graph): Array<[string, string]> {
  const found: Array<[string, string]> = [];
  for (const obj of graph.objs) {
    const name = graph.nameOf.get(obj)!;
    if (
      obj instanceof Story &&
      !(graph.inn.get(obj) ?? []).some((o) => o instanceof Criterion && resolve(o.of) === obj)
    ) {
      found.push([name, "has no criterion: say how one observes it is met"]);
    }
    if (obj instanceof Criterion && resolve(obj.of) === null && !obj.provisional) {
      found.push([name, "belongs to no story; only a provisional criterion may wait for one"]);
    }
    if (obj instanceof Feature && resolve(obj.parent) === null && !obj.serves.length) {
      found.push([name, "is a top-level feature serving no goal"]);
    }
  }
  return found;
}

export function unsatisfied(graph: Graph): Array<[string, string]> {
  if (!graph.objs.some((o) => o instanceof Feature)) return [];
  const met = new Set<KnowledgeObject>();
  for (const o of graph.objs) {
    for (const [, r, t] of graph.edges.get(o) ?? []) {
      if (r === SATISFY) met.add(t);
    }
  }
  const modules = graph.objs.filter((o): o is Module => o instanceof Module);
  const featureMet = (f: Feature): boolean =>
    met.has(f) ||
    (graph.inn.get(f) ?? []).some(
      (o) =>
        (o instanceof Story && resolve(o.of) === f && met.has(o)) ||
        (o instanceof Feature && resolve(o.parent) === f && featureMet(o)),
    );

  const found: Array<[string, string]> = [];
  for (const a of modules) {
    if (resolve(a.parent) === null && ![...graph.within(a)].some((m) => m.satisfies.length > 0)) {
      found.push([
        graph.nameOf.get(a)!,
        "satisfies nothing: name in `satisfies` the features or qualities it, or a part of it, is responsible for",
      ]);
    }
  }
  for (const f of graph.objs) {
    if (f instanceof Feature && !featureMet(f)) {
      found.push([graph.nameOf.get(f)!, "no module satisfies it, one of its stories, or a sub-feature"]);
    }
  }
  for (const s of graph.objs) {
    if (s instanceof Scenario && !s.serves.length) {
      found.push([
        graph.nameOf.get(s)!,
        "serves nothing: name in `serves` the stories, qualities or features this scenario exists for",
      ]);
    }
  }
  return found;
}

/** What one object claims to verify or serve: its test paths exist, and a scenario serves only requirements. */
export function claimProblems(graph: Graph, obj: KnowledgeObject): Array<[string, string]> {
  const name = graph.nameOf.get(obj)!;
  const found: Array<[string, string]> = [];
  const objTests = (obj as unknown as { tests?: readonly string[] }).tests;
  if (!(obj instanceof Criterion) && Array.isArray(objTests) && objTests.length > 0) {
    for (const p of checkTests(objTests, false)) found.push([name, p]);
  }
  if (obj instanceof Scenario) {
    for (const [f, , target] of graph.edges.get(obj) ?? []) {
      if (
        f === "serves" &&
        !(target instanceof Goal) &&
        !(target instanceof Feature) &&
        !(target instanceof Story) &&
        !(target instanceof Quality)
      ) {
        found.push([
          name,
          `serves ${graph.nameOf.get(target)}: a Scenario's \`serves\` names only a Goal, Feature, Story or Quality`,
        ]);
      }
    }
  }
  return found;
}
