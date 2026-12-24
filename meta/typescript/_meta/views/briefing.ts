/** The first layer of the briefing and its health line. */

import { KnowledgeObject, classes } from "../core/model.ts";
import { Project } from "../core/runtime.ts";
import { cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { Module } from "../schema/architecture.ts";
import { Guide, Page, guideName, isGovernanceObject } from "../schema/documents.ts";
import { Criterion, Feature, Goal, Story } from "../schema/requirements.ts";
import { NAMELESS } from "./areas.ts";

export function firstLayer(graph: Graph, project: Project): string {
  const out: string[] = [`# ${project.name}: briefing`];
  const full = graph.objs
    .filter((o) => (o.constructor as typeof KnowledgeObject).full)
    .sort(
      (a, b) =>
        (a instanceof Goal ? 0 : 1) - (b instanceof Goal ? 0 : 1) ||
        cmpStr(a.constructor.name, b.constructor.name) ||
        cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!),
    );
  let shown: Function | null = null;
  for (const obj of full) {
    if (obj.constructor !== shown) {
      shown = obj.constructor;
      out.push("", `## ${shown.name}`);
    }
    out.push("", `### ${graph.nameOf.get(obj)}`, obj.summary, ...obj.prose().filter((p) => p.trim().length > 0));
  }

  const kinds = classes().filter(
    (c) => c !== KnowledgeObject && Object.prototype.hasOwnProperty.call(c, "question"),
  ).length;

  const members = new Map<Module, KnowledgeObject[]>();
  for (const obj of graph.objs) {
    for (const area of graph.areas(obj)) {
      const list = members.get(area) ?? [];
      list.push(obj);
      members.set(area, list);
    }
  }
  const system = graph.systemMembers();

  out.push("", "## Areas");
  const sortedAreas = [...members.entries()]
    .sort((a, b) => cmpStr(graph.nameOf.get(a[0])!, graph.nameOf.get(b[0])!));
  for (const [a, m] of sortedAreas) {
    out.push(`- ${graph.nameOf.get(a)} (${m.length}): ${a.summary}`);
  }
  if (system.length) {
    out.push(`- ${NAMELESS} (${system.length}): architectural objects that touch no module`);
  }

  const cmd = project.command;
  out.push(...agentGuides(graph, cmd));
  out.push(
    "",
    "## Ask further",
    `- a file or a symptom in hand: \`${cmd} where <path>\` names the module that owns the file and what binds a change to it, each rule and rejected option in full`,
    `- a module name: \`${cmd} area <module>\``,
    `- an object name: \`${cmd} show <name>\` prints every field and relation of one object in full`,
    `- every object of a class: \`${cmd} list <Class>\``,
    `- what rests on a premise: \`${cmd} chain <name> [depth]\` (a tree), or \`dependents <name>\` (flat, with distance)`,
    `- \`help\` describes every command; \`check\` runs every check; \`types\` lists the ${kinds} classes of object, each with its question, its object count and its fields`,
  );
  if (graph.objs.some((o) => o instanceof Feature || o instanceof Story || o instanceof Criterion)) {
    out.splice(
      out.length - 1,
      0,
      `- what the product must do: \`${cmd} requirements [situation]\` prints features, stories and criteria, each with how it is verified`,
    );
  }
  if (graph.objs.some((o) => isGovernanceObject(o))) {
    out.splice(
      out.length - 1,
      0,
      `- how this repository and its knowledge are governed: \`${cmd} governance [kind]\` prints standards, placements, rules and managed files`,
    );
  }
  out.splice(
    out.length - 1,
    0,
    `- what to do at one moment of a task: \`${cmd} guide <name>\` reads the standards skill's guides (\`coding\` before you design or change code or recommend a change to an interface, \`defects\` when behaviour differs from what is expected, \`reporting\` before you report) and this project's own, which \`list Guide\` names`,
  );
  return out.join("\n");
}

/** For each agent with stories, what a fresh session of it reads, so it can pick the right one. */
function agentGuides(graph: Graph, cmd: string): string[] {
  const byName = (a: KnowledgeObject, b: KnowledgeObject): number =>
    cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!);
  const led = new Map<KnowledgeObject, Set<Guide | Page>>();
  for (const story of graph.objs) {
    if (!(story instanceof Story)) continue;
    for (const [field, , agent] of graph.edges.get(story) ?? []) {
      if (field !== "agent") continue;
      const guides = led.get(agent) ?? new Set();
      for (const g of graph.guidesOf(story)) guides.add(g);
      led.set(agent, guides);
    }
  }
  const out: string[] = [];
  for (const agent of [...led.keys()].sort(byName)) {
    const guides = [...led.get(agent)!].sort(byName);
    if (guides.length) out.push(`### ${graph.nameOf.get(agent)}`);
    for (const g of guides) {
      const read = g instanceof Guide ? `${cmd} guide ${guideName(g)}` : g.path;
      out.push(`- \`${read}\`: ${g.summary}`);
    }
  }
  return out.length ? ["", "## Agent guides", ...out] : [];
}

function tally(found: ReadonlyArray<readonly [string, string]>, label: string): string {
  const counts = new Map<string, number>();
  for (const [subject] of found) {
    counts.set(subject, (counts.get(subject) ?? 0) + 1);
  }
  const shown = [...counts.entries()]
    .sort((a, b) => cmpStr(a[0], b[0]))
    .map(([s, n]) => `${s} (${n})`);
  const more = shown.length > 10 ? `, +${shown.length - 10} more` : "";
  return `${found.length} ${label}: ${shown.slice(0, 10).join(", ")}${more}`;
}

export function health(
  found: ReadonlyArray<readonly [string, string]>,
  warned: ReadonlyArray<readonly [string, string]> = [],
): string {
  if (!found.length && !warned.length) return "clean";
  const head = found.length ? `${tally(found, "failing")}. Run \`check\` for the details.` : "no failures";
  return [head, ...warned.map(([subject, note]) => `warning: ${subject}: ${note}`)].join("\n");
}
