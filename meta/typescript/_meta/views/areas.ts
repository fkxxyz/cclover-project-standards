/** What belongs to a module: `area`, `where` and the warning over its budget. */

import { KnowledgeObject, estimateTokens, resolve } from "../core/model.ts";
import { fail, utf8Bytes } from "../core/node.ts";
import { cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { Actor, Module, above } from "../schema/architecture.ts";

export const NAMELESS = "(whole system)";

export function objectLine(graph: Graph, obj: KnowledgeObject): string {
  const t = obj.tag();
  const tag = t ? ` [${t}]` : "";
  return `- ${graph.nameOf.get(obj)}${tag}: ${obj.summary}`;
}

export function areaView(graph: Graph, area: Module): [KnowledgeObject[], string] {
  const uses = (graph.inn.get(area) ?? []).filter(
    (m): m is Module => m instanceof Module && m.depends_on.map(resolve).includes(area),
  );
  const parts = graph.objs.filter((m): m is Module => m instanceof Module && resolve(m.parent) === area);
  const names = (mods: readonly KnowledgeObject[]): string => mods.map((m) => graph.nameOf.get(m)).join(", ");
  const deps = area.depends_on.map(resolve).filter((m): m is KnowledgeObject => m instanceof KnowledgeObject);

  const lines: string[] = [`## Area ${graph.nameOf.get(area)}: ${area.summary}`, ...area.binding()];
  if (deps.length) lines.push(`Depends on: ${names(deps)}`);
  if (uses.length) lines.push(`Used by: ${names(uses)}`);
  if (parts.length) {
    lines.push("", `### Parts (${parts.length})`, ...parts.map((m) => objectLine(graph, m)));
  }
  return [graph.members(area), lines.join("\n")];
}

export function groupByClass(
  graph: Graph,
  objs: readonly KnowledgeObject[],
  heading: string,
  binding = false,
  weigh: Map<string, [string, number]> | null = null,
): string[] {
  const byClass = new Map<string, KnowledgeObject[]>();
  for (const obj of objs) {
    const k = obj.constructor.name;
    const list = byClass.get(k) ?? [];
    list.push(obj);
    byClass.set(k, list);
  }
  const out: string[] = [heading];
  // Who the module serves comes first, so a reader who stops early has still seen it.
  const actorFirst = (group: readonly KnowledgeObject[]): number => (group[0] instanceof Actor ? 0 : 1);
  for (const [name, group] of [...byClass.entries()].sort(
    (a, b) => actorFirst(a[1]) - actorFirst(b[1]) || cmpStr(a[0], b[0]),
  )) {
    out.push("", `### ${name} (${group.length})`);
    for (const obj of group) {
      const first = out.length;
      out.push(objectLine(graph, obj));
      if (binding && !(obj instanceof Module)) {
        for (const d of obj.binding()) {
          for (const line of d.split(/\r?\n/)) {
            out.push("  " + line);
          }
        }
      }
      if (weigh !== null) {
        let size = 0;
        for (let i = first; i < out.length; i++) {
          size += utf8Bytes(out[i]!) + 1;
        }
        weigh.set(graph.nameOf.get(obj)!, [name, size]);
      }
    }
  }
  return out;
}

export function whereFor(graph: Graph, part: Module): [string, Map<string, [string, number]>, string] {
  const [baseMembers, heading] = areaView(graph, part);
  const up = above(part);
  const members = [...baseMembers];
  const memberSet = new Set<KnowledgeObject>(members);
  for (const m of up) {
    for (const o of [...(graph.out.get(m) ?? []), ...(graph.inn.get(m) ?? [])]) {
      if (!(o instanceof Module) && (o.constructor as typeof KnowledgeObject).cascades && !memberSet.has(o)) {
        memberSet.add(o);
        members.push(o);
      }
    }
  }
  const within = up.map((m) => graph.nameOf.get(m)).join(" < ");
  const weighed = new Map<string, [string, number]>();
  const printed = groupByClass(graph, members, heading, true, weighed).join("\n");
  return [printed, weighed, within];
}

/** What `area` prints for a module's name, or for `system`. */
export function areaListing(graph: Graph, name: string): string[] {
  if (name === "system") {
    return groupByClass(graph, graph.systemMembers(), `## Area ${NAMELESS}`);
  }
  const area = graph.find(name);
  if (!(area instanceof Module)) fail(`not a module: ${name}`);
  const [members, heading] = areaView(graph, area);
  return groupByClass(graph, members, heading);
}

/** What `where` prints for a project-relative path. */
export function whereReport(graph: Graph, path: string, budget: number | null): string[] {
  const part = graph.owner(path);
  if (part === null) fail(`no module owns ${path}`);
  const [body, weighed, within] = whereFor(graph, part);
  const used = graph.usedBecause(path);
  const printed = `${path} belongs to ${graph.nameOf.get(part)}${within ? `, part of ${within}` : ""}${used ? `\n${used}` : ""}\n${body}`;
  return [printed, ...overBudget(printed, weighed, budget)];
}

export function overBudget(
  printed: string,
  weighed: Map<string, [string, number]>,
  budget: number | null,
): string[] {
  const tokens = estimateTokens(printed);
  if (budget === null || tokens <= budget) return [];
  const byClass = new Map<string, number>();
  const counts = new Map<string, number>();
  for (const [, [cls, size]] of weighed.entries()) {
    byClass.set(cls, (byClass.get(cls) ?? 0) + size);
    counts.set(cls, (counts.get(cls) ?? 0) + 1);
  }
  const kb = (n: number): string => `${(n / 1000).toFixed(1)} KB`;
  const largest = [...byClass.keys()].sort((a, b) => byClass.get(b)! - byClass.get(a)!).slice(0, 3);
  const topObjects = [...weighed.keys()].sort((a, b) => weighed.get(b)![1] - weighed.get(a)![1]).slice(0, 3);
  return [
    "",
    `warning: this output is ${kb(utf8Bytes(printed))} (about ${tokens.toLocaleString("en-US")} tokens), over the project's where budget of ${budget.toLocaleString("en-US")}.`,
    "  largest classes: " + largest.map((c) => `${c} ${kb(byClass.get(c)!)} (${counts.get(c)})`).join(", "),
    "  longest objects: " + topObjects.map((n) => `${n} ${kb(weighed.get(n)![1])}`).join(", "),
    "  A reader who cannot take all of this in should not edit here blind: shorten the longest objects your change touches, tell the user which remain, and do not raise the budget to silence this.",
  ];
}
