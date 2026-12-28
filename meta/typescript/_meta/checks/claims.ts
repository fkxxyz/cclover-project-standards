/** The claims: the requirement tree is whole, what is required is delivered and verified, and tests exist. */

import { KnowledgeObject, resolve, testsOf } from "../core/model.ts";
import { NODE_LIMIT } from "../core/runtime.ts";
import { charLength } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { Constraint, Module, Topic, above } from "../schema/architecture.ts";
import { listedRequirements, wholeRequirementsLines } from "../views/queries.ts";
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
    if (obj instanceof Criterion && !obj.tests.length && !obj.manual) {
      found.push([name, "no test or manual check verifies it: name one"]);
    }
    if (obj instanceof Criterion && resolve(obj.of) === null && !obj.provisional) {
      found.push([name, "belongs to no story; only a provisional criterion may wait for one"]);
    }
    if (obj instanceof Feature && resolve(obj.parent) === null && !obj.serves.length) {
      found.push([name, "is a top-level feature serving no goal"]);
    }
  }
  return [...found, ...topicProblems(graph)];
}

/** When the whole list exceeds one node, every listed constraint, quality and feature is held by a topic. */
export function topicProblems(graph: Graph): Array<[string, string]> {
  if (charLength(wholeRequirementsLines(graph).join("\n")) <= NODE_LIMIT) return [];
  const held = new Set<KnowledgeObject>();
  for (const topic of graph.objs) {
    if (!(topic instanceof Topic)) continue;
    for (const [field, , target] of graph.edges.get(topic) ?? []) {
      if (field === "holds") held.add(target);
    }
  }
  return listedRequirements(graph)
    .filter((o) => (o instanceof Constraint || o instanceof Quality || o instanceof Feature) && !held.has(o))
    .map((o) => [graph.nameOf.get(o)!, "no topic holds it: name it in the holds of a topic so a change finds it"]);
}

/** Every requirement is delivered: every module answers for a confirmed one, itself, through its whole or through a
 * part, the project says who uses it, and no feature, story, quality or goal is left without what delivers it. */
export function undelivered(graph: Graph): Array<[string, string]> {
  const held = (obj: KnowledgeObject, field: string): KnowledgeObject[] =>
    (graph.edges.get(obj) ?? []).filter(([f]) => f === field).map(([, , t]) => t);
  const modules = graph.objs.filter((o): o is Module => o instanceof Module);
  const features = graph.objs.filter((o): o is Feature => o instanceof Feature);
  const stories = graph.objs.filter((o): o is Story => o instanceof Story);
  const qualities = graph.objs.filter((o): o is Quality => o instanceof Quality);
  const goals = graph.objs.filter((o): o is Goal => o instanceof Goal);
  const met = new Set(modules.flatMap((m) => held(m, "satisfies")));
  const answers = (m: Module): boolean =>
    held(m, "satisfies").some(
      (t) => (t instanceof Feature || t instanceof Story || t instanceof Quality) && !t.provisional,
    );
  const delivered = (quality: KnowledgeObject): boolean => {
    const seen = new Set([quality]);
    for (const need of seen) {
      if (met.has(need)) return true;
      for (const q of qualities) {
        if (held(q, "refines").includes(need)) seen.add(q);
      }
    }
    return false;
  };

  const found: Array<[string, string]> = [];
  const fail = (objs: readonly KnowledgeObject[], problem: string): void => {
    for (const o of objs) found.push([graph.nameOf.get(o)!, problem]);
  };
  fail(
    modules.filter((m) => ![...above(m), ...graph.within(m)].some(answers)),
    "satisfies no confirmed requirement: name in `satisfies` the feature, story or quality it, its whole or one of its parts is responsible for, a built-in `control.*` quality included, and ask the user only for product behaviour none of them covers",
  );
  if (stories.every((s) => s.provisional)) {
    found.push(["structure", "no confirmed story: ask the user who uses the project and what they want to get done, as only they confirm a requirement"]);
  }
  const parts = new Set(features.flatMap((f) => held(f, "parent")));
  const told = new Set(stories.flatMap((s) => held(s, "of")));
  fail(
    features.filter((f) => !parts.has(f) && !told.has(f)),
    "has no story: say who wants what from it",
  );
  fail(
    stories.filter((s) => !met.has(s)),
    "no module satisfies it: name it in the `satisfies` of the module that delivers it",
  );
  fail(
    stories.filter((s) => held(s, "agent").length && !graph.guidesOf(s).length),
    "no guide serves it: an agent remembers nothing, so name it in the `serves` of the guide that takes a fresh one through it",
  );
  fail(
    qualities.filter((q) => !q.isCarried() && !delivered(q)), // the skill delivers what it carries
    "no module satisfies it or a quality that refines it",
  );
  const reached = new Set([
    ...features.flatMap((f) => held(f, "serves")),
    ...qualities.flatMap((q) => held(q, "refines")),
  ]);
  fail(
    goals.filter((g) => !reached.has(g)),
    "no feature serves it and no quality refines it",
  );
  return found;
}

/** The test paths an object names exist; a Criterion checks its own, more strictly. */
export function claimProblems(graph: Graph, obj: KnowledgeObject): Array<[string, string]> {
  if (obj instanceof Criterion) return [];
  const name = graph.nameOf.get(obj)!;
  return checkTests(testsOf(obj)).map((p) => [name, p]);
}
