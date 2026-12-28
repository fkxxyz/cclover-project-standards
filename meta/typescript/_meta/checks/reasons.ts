/** Reasons: missing, ungrounded and over-carried ones. */

import { KnowledgeObject, REFINE, RESTS_ON, many, resolve } from "../core/model.ts";
import { Project, runnerCommand } from "../core/runtime.ts";
import { cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { Concept, Constraint, Debt, Decision, Strategy } from "../schema/architecture.ts";
import { Document, Guide, Page, Section } from "../schema/documents.ts";
import { Placement, Rule, Standard } from "../schema/governance.ts";
import { Criterion, Feature, Goal, Problem, Quality, Story } from "../schema/requirements.ts";

/** What a reason may not name: any rule could fit a goal, feature, story or problem. */
const BROAD = [Goal, Feature, Story, Problem];
/** The documents whose reasons name the need they are for, not a rule kept true. */
const DOCUMENTS = [Document, Guide, Page, Section];
/** What says in `why` how the requirement it names would fail without it. */
const SAID_WHY = [Constraint, Strategy, Concept, Decision, Standard, Placement, Rule];

export function reasonStructure(
  graph: Graph,
  project: Project,
): [Array<[string, string]>, Array<[string, string]>] {
  const cited = new Map<KnowledgeObject, Set<KnowledgeObject>>();
  const parts = new Map<KnowledgeObject, KnowledgeObject[]>();

  for (const obj of graph.objs) {
    const cls = obj.constructor as typeof KnowledgeObject;
    const set = new Set<KnowledgeObject>();
    for (const [f, r, t] of graph.edges.get(obj) ?? []) {
      if (r === RESTS_ON && cls.reasoned && f === cls.reasoned) {
        set.add(t);
      }
      if (r === REFINE) {
        const list = parts.get(t) ?? [];
        list.push(obj);
        parts.set(t, list);
      }
    }
    cited.set(obj, set);
  }

  const withinNeed = (need: KnowledgeObject): Set<KnowledgeObject> => {
    const out = new Set<KnowledgeObject>();
    for (const part of parts.get(need) ?? []) {
      out.add(part);
      for (const sub of withinNeed(part)) out.add(sub);
    }
    return out;
  };

  const label = (o: KnowledgeObject): string => graph.nameOf.get(o)!;
  const carried = new Map<KnowledgeObject, KnowledgeObject[]>();
  for (const [obj, targets] of cited.entries()) {
    for (const t of targets) {
      const list = carried.get(t) ?? [];
      list.push(obj);
      carried.set(t, list);
    }
  }

  const failed: Array<[string, string]> = [];
  const warned: Array<[string, string]> = [];

  for (const [target, dependents] of carried.entries()) {
    if (parts.has(target)) {
      const subParts = withinNeed(target);
      for (const dep of dependents) {
        const depCited = cited.get(dep)!;
        const named = [...depCited].filter((x) => subParts.has(x)).sort((a, b) => cmpStr(label(a), label(b)));
        failed.push([
          label(dep),
          named.length
            ? `names ${label(target)} and its part ${label(named[0]!)}: drop ${label(target)}`
            : `names ${label(target)}, which is refined into ${parts.get(target)!.map(label).join(", ")}: name the part it rests on`,
        ]);
      }
    }
    if (project.reason_limit !== null && dependents.length > project.reason_limit) {
      const kinds = new Map<string, number>();
      for (const dep of dependents) {
        const k = dep.constructor.name;
        kinds.set(k, (kinds.get(k) ?? 0) + 1);
      }
      const mix = [...kinds.entries()]
        .sort((a, b) => b[1] - a[1])
        .slice(0, 4)
        .map(([k, n]) => `${n} ${k}`)
        .join(", ");
      warned.push([
        label(target),
        `${dependents.length} objects name it as their reason (${mix}), more than the ${project.reason_limit} a reason may carry, so it is probably several dimensions: ` +
          (target instanceof Goal || target instanceof Quality
            ? "refine it into one quality for each, and move each dependent to the one it rests on"
            : "give each dependent the reason it really rests on"),
      ]);
    }
  }

  return [failed, warned];
}

/** What a reason names that any rule could fit: a goal, feature, story or problem, or a quality with no measurable
 * target. A strategy may name the goal it approaches. */
function specificReason(graph: Graph, obj: KnowledgeObject): string[] {
  const cls = obj.constructor as typeof KnowledgeObject;
  const field = cls.reasoned;
  const cmd = runnerCommand();
  const tail =
    `name the criterion or measurable quality it keeps true (\`${cmd} list Criterion\`, \`${cmd} list Quality\`), ` +
    "or add one and have the user confirm it, or delete the rule";
  const found: string[] = [];
  for (const [f, , target] of graph.edges.get(obj) ?? []) {
    if (f !== field) continue;
    if (BROAD.some((c) => target instanceof c) && !(obj instanceof Strategy && target instanceof Goal)) {
      found.push(`\`${field}\` names ${graph.nameOf.get(target)}, a ${target.constructor.name}: ${tail}`);
    } else if (target instanceof Quality && !target.target) {
      found.push(
        `\`${field}\` names ${graph.nameOf.get(target)}, a Quality with no measurable target: ${tail}`,
      );
    }
  }
  return found;
}

/** A rule or choice says how the requirement it names would fail without it; a rule of the meta-code carries its own. */
function saysWhy(obj: KnowledgeObject): string[] {
  if (!SAID_WHY.some((c) => obj instanceof c)) return [];
  if (obj instanceof Rule && Object.hasOwn(obj.constructor, "own_need")) return [];
  const why = (obj as unknown as { why: string }).why;
  if (why.trim()) return [];
  return ["says no why: say how the requirement it names would fail without it"];
}

/** Whether one object's reason holds: a grounded one leads to a confirmed requirement, any other names an object,
 * the reason names the criterion or measurable quality it keeps true, and a rule or choice says its `why`. */
export function ownReason(graph: Graph, obj: KnowledgeObject): Array<[string, string]> {
  const cls = obj.constructor as typeof KnowledgeObject;
  if (!cls.reasoned) return [];
  const name = graph.nameOf.get(obj)!;
  const found: Array<[string, string]> = [];
  if (!DOCUMENTS.some((c) => obj instanceof c)) {
    for (const p of specificReason(graph, obj)) found.push([name, p]);
  }
  for (const p of saysWhy(obj)) found.push([name, p]);
  if (!cls.grounded) {
    const given = many((obj as unknown as Record<string, unknown>)[cls.reasoned]).map((v) => resolve(v));
    if (!given.some((v) => v instanceof KnowledgeObject)) {
      found.push([name, `gives no reason: \`${cls.reasoned}\` references no requirement, fact or other object`]);
    }
    return found;
  }
  const reached = needsReached(graph, obj);
  if (reached.some((need) => !need.provisional)) return found;
  if (reached.length) {
    const names = reached.map((need) => graph.nameOf.get(need)!).sort(cmpStr).join(", ");
    found.push([
      name,
      `\`${cls.reasoned}\` reaches only unconfirmed requirements (${names}): ask the user to confirm them`,
    ]);
    return found;
  }
  found.push([
    name,
    `\`${cls.reasoned}\` reaches no confirmed feature, story, criterion or quality: name the one it serves, the project's own or a built-in \`control.*\` quality (\`list Quality\`), and ask the user only for product behaviour none of them covers`,
  ]);
  return found;
}

/** The requirements that chains of reason fields, and no other relation, lead to from an object. */
function needsReached(graph: Graph, obj: KnowledgeObject): Array<Feature | Story | Criterion | Quality> {
  const needs: Array<Feature | Story | Criterion | Quality> = [];
  const seen = new Set([obj]);
  for (const current of seen) {
    const reasoned = (current.constructor as typeof KnowledgeObject).reasoned;
    for (const [field, , target] of graph.edges.get(current) ?? []) {
      if (field !== reasoned || seen.has(target)) continue;
      if (
        target instanceof Feature ||
        target instanceof Story ||
        target instanceof Criterion ||
        target instanceof Quality
      ) {
        if (!needs.includes(target)) needs.push(target);
      } else {
        seen.add(target);
      }
    }
  }
  return needs;
}

/** Hand-written prose is a standing exception: a document fails until a Decision that only it rests on says why.
 * One whose prose is still to leave is warned as such instead. */
export function sharedReasons(graph: Graph): Array<[string, string]> {
  const reasons = new Map(
    graph.objs
      .filter((o): o is Document => o instanceof Document)
      .map((o) => [o, many(o.because).map(resolve)]),
  );
  const failed: Array<[string, string]> = [];
  for (const [doc, given] of reasons) {
    if (doc.unmigrated.length || given.some((g) => g instanceof Debt)) continue;
    const decisions = given.filter((g): g is Decision => g instanceof Decision);
    const shared = decisions.filter((d) => [...reasons].some(([o, other]) => o !== doc && other.includes(d)));
    if (!decisions.length || shared.length < decisions.length) continue;
    const names = shared.map((d) => graph.nameOf.get(d) ?? "?").join(", ");
    failed.push([
      graph.nameOf.get(doc)!,
      `${doc.path}: hand-written prose whose reason (${names}) is shared with another document, so it excuses neither: give it a Decision only it rests on, or turn it into objects`,
    ]);
  }
  return failed;
}
