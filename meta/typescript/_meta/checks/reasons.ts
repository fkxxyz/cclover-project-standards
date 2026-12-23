/** Reasons: missing, unknown and over-carried ones. */

import { KnowledgeObject, REFINE, RESTS_ON, many, resolve } from "../core/model.ts";
import { Project } from "../core/runtime.ts";
import { cmpStr } from "../core/text.ts";
import { Unknown } from "../core/elements.ts";
import { Graph } from "../graph.ts";
import { Debt, Decision } from "../schema/architecture.ts";
import { Document } from "../schema/documents.ts";
import { Goal, Quality } from "../schema/requirements.ts";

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

/** Whether one object gives a reason: [failures, warnings]. */
export function ownReason(graph: Graph, obj: KnowledgeObject): [Array<[string, string]>, Array<[string, string]>] {
  const cls = obj.constructor as typeof KnowledgeObject;
  if (!cls.reasoned) return [[], []];
  const name = graph.nameOf.get(obj)!;
  const given = many((obj as unknown as Record<string, unknown>)[cls.reasoned]).map((v) => resolve(v));
  const unknowns = cls.reasoned === "because" ? given.filter((v): v is Unknown => v instanceof Unknown) : [];
  const warned: Array<[string, string]> = unknowns.map((u) => [name, u.note ? `reason unknown: ${u.note}` : "reason unknown"]);
  if (cls.class_reason || unknowns.length || given.some((v) => v instanceof KnowledgeObject)) return [[], warned];
  return [
    [[name, `gives no reason: \`${cls.reasoned}\` references no requirement, fact or other object, and its class gives none`]],
    warned,
  ];
}

/** Hand-written prose is a standing exception: a document warns until a Decision that only it rests on says why.
 * One whose prose is still to leave is warned as such instead. */
export function sharedReasons(graph: Graph): Array<[string, string]> {
  const reasons = new Map(
    graph.objs
      .filter((o): o is Document => o instanceof Document)
      .map((o) => [o, many(o.because).map(resolve)]),
  );
  const warned: Array<[string, string]> = [];
  for (const [doc, given] of reasons) {
    if (doc.unmigrated.length || given.some((g) => g instanceof Debt)) continue;
    const decisions = given.filter((g): g is Decision => g instanceof Decision);
    const shared = decisions.filter((d) => [...reasons].some(([o, other]) => o !== doc && other.includes(d)));
    if (!decisions.length || shared.length < decisions.length) continue;
    const names = shared.map((d) => graph.nameOf.get(d) ?? "?").join(", ");
    warned.push([
      graph.nameOf.get(doc)!,
      `${doc.path}: hand-written prose whose reason (${names}) is shared with another document, so it excuses neither: give it a Decision only it rests on, or turn it into objects`,
    ]);
  }
  return warned;
}
