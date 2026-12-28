/** The requirement tree as the views read it: what a feature or story is made of, what it is met by, and what a rule rests on. */

import { KnowledgeObject, REFINE, many, resolve } from "../core/model.ts";
import { Graph } from "../graph.ts";
import { Module } from "../schema/architecture.ts";
import { Agent, Criterion, Feature, Goal, Need, Story } from "../schema/requirements.ts";
import { cmpStr } from "../core/text.ts";

/** A requirement's line: a story's want, any other need's summary. */
export function text(req: KnowledgeObject): string {
  return req instanceof Story ? req.want : req.summary;
}

/** What names `req` as its parent or its feature: sub-features and stories, or a story's criteria. */
export function partsOf(graph: Graph, req: KnowledgeObject): KnowledgeObject[] {
  return (graph.inn.get(req) ?? []).filter((c) =>
    (graph.edges.get(c) ?? []).some(([field, , target]) => (field === "parent" || field === "of") && target === req),
  );
}

/** The criteria a requirement is met by: a story's own, and a feature's through its stories and sub-features. */
export function criteriaOf(graph: Graph, req: KnowledgeObject): KnowledgeObject[] {
  if (req instanceof Criterion) return [req];
  const out: KnowledgeObject[] = [];
  for (const child of partsOf(graph, req)) {
    if (child instanceof Criterion || child instanceof Feature || child instanceof Story) {
      out.push(...criteriaOf(graph, child));
    }
  }
  return out;
}

/** The requirements the modules name in `satisfies`, a criterion standing for its story. */
export function satisfied(graph: Graph, modules: KnowledgeObject[]): Set<KnowledgeObject> {
  const out = new Set<KnowledgeObject>();
  for (const m of modules) {
    for (const [field, , target] of graph.edges.get(m) ?? []) {
      if (field !== "satisfies" || !(target instanceof Need)) continue;
      const story = target instanceof Criterion ? (resolve(target.of) as unknown) : null;
      out.add(story instanceof Story ? story : target);
    }
  }
  return out;
}

function refines(graph: Graph, req: KnowledgeObject): KnowledgeObject[] {
  return (graph.edges.get(req) ?? []).filter(([, relation]) => relation === REFINE).map(([, , target]) => target);
}

function reachesGoal(graph: Graph, need: KnowledgeObject, seen = new Set<KnowledgeObject>()): boolean {
  if (need instanceof Goal) return true;
  if (seen.has(need)) return false;
  seen.add(need);
  return refines(graph, need).some((target) => reachesGoal(graph, target, seen));
}

/** What `req` hangs under in the requirement tree: a story's feature, a feature's parent feature, or a need whose
 * `refines` reaches a goal under that refined need. */
export function parentOf(graph: Graph, req: KnowledgeObject): KnowledgeObject | null {
  if (req instanceof Story) return (resolve(req.of) as KnowledgeObject | null) ?? null;
  if (req instanceof Feature) return (resolve(req.parent) as KnowledgeObject | null) ?? null;
  for (const target of refines(graph, req)) {
    if (target instanceof Need && reachesGoal(graph, target)) return target;
  }
  return null;
}

/** The top-level requirement `req` hangs under. */
export function rootOf(graph: Graph, req: KnowledgeObject): KnowledgeObject {
  let cur = req;
  for (let parent = parentOf(graph, cur); parent !== null; parent = parentOf(graph, cur)) cur = parent;
  return cur;
}

/** The requirements hanging under `req`, in the one fixed order every view numbers them by. */
export function childrenOf(graph: Graph, req: KnowledgeObject): KnowledgeObject[] {
  const kids = (graph.inn.get(req) ?? []).filter((c) => c instanceof Need && parentOf(graph, c) === req);
  return kids.sort((a, b) => cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!));
}

/** Every story beneath the feature, at any depth. */
export function storiesUnder(graph: Graph, feature: Feature): KnowledgeObject[] {
  const out: KnowledgeObject[] = [];
  for (const child of childrenOf(graph, feature)) {
    if (child instanceof Story) out.push(child);
    else out.push(...storiesUnder(graph, child as Feature));
  }
  return out;
}

/** Every need beneath `need` through `refines`, at any depth. */
export function needsUnder(graph: Graph, need: KnowledgeObject): KnowledgeObject[] {
  const out: KnowledgeObject[] = [];
  for (const child of childrenOf(graph, need)) {
    out.push(child, ...needsUnder(graph, child));
  }
  return out;
}

/**
 * The nearest requirements a rule rests on, following `because` and `serves` through other objects; a criterion stands
 * for its story.
 */
export function reached(graph: Graph, rule: KnowledgeObject): KnowledgeObject[] {
  const found: KnowledgeObject[] = [];
  const seen = new Set<KnowledgeObject>([rule]);
  const queue: KnowledgeObject[] = [rule];
  while (queue.length) {
    const obj = queue.shift()!;
    for (const [field, , target] of graph.edges.get(obj) ?? []) {
      if ((field !== "because" && field !== "serves") || seen.has(target)) continue;
      seen.add(target);
      if (target instanceof Criterion) {
        const story = resolve(target.of) as KnowledgeObject | null;
        if (story && !found.includes(story)) found.push(story);
      } else if (target instanceof Need) {
        if (!found.includes(target)) found.push(target);
      } else {
        queue.push(target);
      }
    }
  }
  return found;
}

/** The requirements the object serves: those its `because` or `serves` chain reaches, and a module's `satisfies`. */
export function served(graph: Graph, obj: KnowledgeObject): KnowledgeObject[] {
  const found = reached(graph, obj);
  if (obj instanceof Module) {
    for (const req of satisfied(graph, [obj])) {
      if (!found.includes(req)) found.push(req);
    }
  }
  return found.sort((a, b) => cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!));
}

/** `as <who>`, with `; in <situation>` when the story names one and `situation` asks for it. */
export function who(graph: Graph, story: Story, situation = true): string {
  const name = (o: KnowledgeObject) => graph.nameOf.get(o)!;
  const objects = (raw: unknown): KnowledgeObject[] =>
    many(raw as never)
      .map((x) => resolve(x as never) as unknown)
      .filter((x): x is KnowledgeObject => x instanceof KnowledgeObject);
  const users = objects(story.user);
  const agents = objects(story.agent);
  let names: string;
  if (users.length && agents.length) {
    names = `${users.map(name).join(", ")} or ${agents.map(name).join(", ")}`;
  } else if (agents.length) {
    const acts = [
      ...new Set(agents.flatMap((a) => (a instanceof Agent ? objects(a.acts_for) : []))),
    ];
    names = `${agents.map(name).join(", ")} for ${acts.map(name).join(", ")}`;
  } else {
    names = users.map(name).join(", ");
  }
  const sit = resolve(story.situation) as KnowledgeObject | null;
  const where = situation && sit instanceof KnowledgeObject ? `; in ${name(sit)}` : "";
  return `as ${names}${where}`;
}
