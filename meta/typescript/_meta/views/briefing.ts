/** The first layer of the briefing and its health block. */

import { KnowledgeObject } from "../core/model.ts";
import { OVERRUNS, Project } from "../core/runtime.ts";
import { cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { Module, Topic } from "../schema/architecture.ts";
import { Guide, Page, guideName } from "../schema/documents.ts";
import { Standard } from "../schema/governance.ts";
import { Goal, Story } from "../schema/requirements.ts";
import { NAMELESS } from "./areas.ts";
import { acceptedName, shortNames } from "./tree.ts";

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
    const sentences = obj instanceof Standard ? obj.prose() : [obj.summary, ...obj.prose()];
    out.push("", ...sentences.filter((p) => p.trim().length > 0));
  }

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
  const sortedAreas = [...members.entries()].sort((a, b) => cmpStr(graph.nameOf.get(a[0])!, graph.nameOf.get(b[0])!));
  for (const [a] of sortedAreas) {
    out.push(`- ${acceptedName(graph, a)}: ${a.summary}`);
  }
  if (system.length) {
    out.push(`- ${NAMELESS}: architectural objects that touch no module`);
  }

  const cmd = project.command;
  out.push(...agentGuides(graph, cmd));
  out.push(...requirementsTopics(graph, cmd));
  out.push(
    "",
    "## Ask further",
    `- \`${cmd} where <path>\`: the module owning a file and its rules; \`${cmd} area <module>\`: a module's requirements and objects`,
    `- \`${cmd} show <name>\`: one object in full; \`${cmd} dependents <name>\`: what rests on it`,
    `- \`${cmd} help\`: every command`,
  );
  return out.join("\n");
}

/** For each agent with stories, the names of the guides and pages a fresh session of it reads. */
function agentGuides(graph: Graph, cmd: string): string[] {
  const byName = (a: KnowledgeObject, b: KnowledgeObject): number => cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!);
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
  const agents = [...led.keys()].sort(byName);
  const labels = shortNames(graph, agents);
  for (const agent of agents) {
    const names = [...led.get(agent)!]
      .sort(byName)
      .map((g) => (g instanceof Guide ? guideName(g) : g.path));
    if (names.length) out.push(`- ${labels.get(agent)}: ${names.map((n) => `\`${n}\``).join(", ")}`);
  }
  const how = `Open a name after a colon with \`${cmd} guide <name>\`; a path is a file to read.`;
  return out.length ? ["", "## Agent guides", how, ...out] : [];
}

/** The short section naming the requirements to read before designing a change. */
function requirementsTopics(graph: Graph, cmd: string): string[] {
  const topics = graph.objs
    .filter((o): o is Topic => o instanceof Topic)
    .sort((a, b) => cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!));
  if (!topics.length) {
    return ["", "## Requirements", `Before designing a change, read \`${cmd} requirements\` for what binds it.`];
  }
  const labels = shortNames(graph, topics);
  return [
    "",
    "## Requirements",
    `Before designing a change, read \`${cmd} requirements <topic>\` for every topic it touches:`,
    ...topics.map((t) => `- ${labels.get(t)}: ${t.summary}`),
  ];
}

/**
 * One line with the failing and warning counts and the command that lists them. A check cut off at its time limit is
 * counted apart, because it may have found nothing or a hundred failures.
 */
export function health(
  _graph: Graph,
  found: ReadonlyArray<readonly [string, string]>,
  warned: ReadonlyArray<readonly [string, string]>,
  cmd: string,
): string {
  const cut = found.filter((failure) => OVERRUNS.has(failure)).length;
  const parts: string[] = [];
  if (found.length > cut) parts.push(`${found.length - cut} failing`);
  if (warned.length) parts.push(`${warned.length} ${warned.length === 1 ? "warning" : "warnings"}`);
  if (cut) {
    parts.push(`${cut} ${cut === 1 ? "check" : "checks"} did not finish in time, so the counts are incomplete`);
    return `${parts.join(", ")}: \`${cmd} check\` runs every check to the end`;
  }
  if (!parts.length) return "clean";
  return `${parts.join(", ")}: \`${cmd} check\` lists them`;
}

/** What `python -m knowledge` prints: the first layer and its health block. */
export function briefingText(
  graph: Graph,
  layer: string,
  found: ReadonlyArray<readonly [string, string]>,
  warned: ReadonlyArray<readonly [string, string]>,
  cmd: string,
): string {
  return `${layer}\n\n## Health\n${health(graph, found, warned, cmd)}`;
}
