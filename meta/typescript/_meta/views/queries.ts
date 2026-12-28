/**
 * The listings of requirements, governance, class objects and what rests on an object, each a node of the tree.
 * Each listing is a spec (heading, entries, command) that `tree.node` prints for a prefix; the checks walk the same specs.
 */

import { KnowledgeObject, resolve } from "../core/model.ts";
import { fail } from "../core/node.ts";
import { NODE_LIMIT, Project, runnerCommand } from "../core/runtime.ts";
import { Graph } from "../graph.ts";
import { Document, Generated } from "../schema/documents.ts";
import { Constraint, Topic } from "../schema/architecture.ts";
import { GovernanceKind, Placement, Rule, Standard } from "../schema/governance.ts";
import { Criterion, Feature, Goal, Quality, Situation, Story } from "../schema/requirements.ts";
import { charLength, cmpStr } from "../core/text.ts";
import { criteriaOf, partsOf, storiesUnder, text, who } from "./needs.ts";
import { type Entries, node, shortNames } from "./tree.ts";

function count(n: number, noun: string, plural = ""): string {
  return `${n} ${n === 1 ? noun : plural || noun + "s"}`;
}

function featureText(graph: Graph, feature: Feature): string {
  const stories = storiesUnder(graph, feature);
  return `${feature.summary} (${count(stories.length, "story", "stories")}, ${count(criteriaOf(graph, feature).length, "criterion", "criteria")})`;
}

export type Spec = [string[], Entries, string];

function confirmed(obj: KnowledgeObject): boolean {
  return !obj.isCarried() && !(obj as { provisional?: boolean }).provisional;
}

function closing(): string {
  const cmd = runnerCommand();
  return `\`${cmd} show <a few words of a line>\` opens one with its rules; \`${cmd} dependents <words>\` lists what rests on it.`;
}

/** The requirements and constraints the whole list prints, in name order. */
export function listedRequirements(graph: Graph): KnowledgeObject[] {
  return graph.objs
    .filter(
      (o) =>
        confirmed(o) &&
        (o instanceof Goal ||
          o instanceof Constraint ||
          o instanceof Quality ||
          o instanceof Feature ||
          o instanceof Story),
    )
    .sort((a, b) => cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!));
}

function directStories(graph: Graph, feature: Feature): KnowledgeObject[] {
  return partsOf(graph, feature).filter((o) => o instanceof Story && confirmed(o));
}

/** The requirements grouped under short headings, each line a full sentence and no object name or count. */
function sections(graph: Graph, raw: readonly KnowledgeObject[]): string[] {
  const name = (o: KnowledgeObject) => graph.nameOf.get(o)!;
  const items = raw
    .filter(confirmed)
    .sort((a, b) => cmpStr(name(a), name(b)));
  const goals = items.filter((o) => o instanceof Goal);
  const constraints = items.filter((o) => o instanceof Constraint);
  const qualities = items.filter((o) => o instanceof Quality);
  const features = items.filter((o) => o instanceof Feature);
  const carried = new Set<KnowledgeObject>();
  const featureLines: string[] = [];
  for (const feature of features) {
    featureLines.push(`- ${feature.summary}`);
    for (const e of feature.excludes) featureLines.push(`  - Excludes: ${e}`);
    for (const story of directStories(graph, feature).sort((a, b) => cmpStr(name(a), name(b)))) {
      carried.add(story);
      featureLines.push(`  - ${text(story)}`);
    }
  }
  const stories = items.filter((o) => o instanceof Story && !carried.has(o));
  const criteria = items.filter((o) => o instanceof Criterion);
  const groups: Array<[string, string[]]> = [
    ["Goals", goals.map((o) => `- ${o.summary}`)],
    ["Constraints", constraints.map((o) => `- ${o.summary}`)],
    ["Qualities", qualities.map((o) => `- ${o.summary}`)],
    ["Features", featureLines],
    ["Stories", stories.map((o) => `- ${text(o)}`)],
    ["Criteria", criteria.map((o) => `- ${o.summary}`)],
  ];
  const out: string[] = [];
  for (const [title, lines] of groups) {
    if (lines.length) {
      if (out.length) out.push("");
      out.push(`### ${title}`, ...lines);
    }
  }
  return out;
}

/** Every requirement and constraint of the project, when it fits one node. */
export function wholeRequirementsLines(graph: Graph): string[] {
  const body = sections(graph, listedRequirements(graph));
  return ["## Requirements", "", ...(body.length ? body : ["(none)"]), "", closing()];
}

function topics(graph: Graph): Topic[] {
  return graph.objs
    .filter((o): o is Topic => o instanceof Topic)
    .sort((a, b) => cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!));
}

function topicsListing(graph: Graph): string[] {
  const list = topics(graph);
  const labels = shortNames(graph, list);
  const heading = `## Requirements, open each with \`${runnerCommand()} requirements <topic>\``;
  const entries = list.length ? list.map((t) => `- ${labels.get(t)}: ${t.summary}`) : ["(none)"];
  return [heading, ...entries, "", closing()];
}

/** What `requirements` prints with no argument: the whole list, or the topics when it does not fit. */
export function requirementsListing(graph: Graph): string[] {
  const whole = wholeRequirementsLines(graph);
  if (!topics(graph).length && charLength(whole.join("\n")) <= NODE_LIMIT) return whole;
  return topicsListing(graph);
}

/** What `requirements <topic>` prints: everything the topic holds, in full. */
export function topicLines(graph: Graph, topic: Topic): string[] {
  const held = (graph.edges.get(topic) ?? []).filter(([field]) => field === "holds").map(([, , t]) => t);
  const body = sections(graph, held);
  const label = shortNames(graph, topics(graph)).get(topic);
  return [
    `## ${label}: ${topic.summary}`,
    "",
    ...(body.length ? body : ["(none)"]),
    "",
    closing(),
  ];
}

export function topSpec(graph: Graph): Spec {
  const tops = graph.objs
    .filter((f): f is Feature => f instanceof Feature && resolve(f.parent) === null)
    .map((f) => [graph.nameOf.get(f)!, featureText(graph, f)] as const);
  return [["## Requirements"], tops, `${runnerCommand()} requirements`];
}

/** A feature's sub-features and stories, one line each, under its heading and excludes. */
export function featureSpec(graph: Graph, feature: Feature): Spec {
  const name = graph.nameOf.get(feature)!;
  const entries: Array<readonly [string, string]> = [];
  for (const child of partsOf(graph, feature)) {
    if (child instanceof Feature) entries.push([graph.nameOf.get(child)!, featureText(graph, child)]);
    else if (child instanceof Story) entries.push([graph.nameOf.get(child)!, `${child.summary} (${who(graph, child)})`]);
  }
  const heading = [`## ${name}: ${feature.summary}`, ...feature.excludes.map((e) => `Excludes: ${e}`)];
  return [heading, entries, `${runnerCommand()} requirements ${name}`];
}

/** Every story that happens in a situation. */
export function situationSpec(graph: Graph, situation: Situation): Spec {
  const name = graph.nameOf.get(situation)!;
  const entries = graph.objs
    .filter((s): s is Story => s instanceof Story && resolve(s.situation) === situation)
    .map((s) => [graph.nameOf.get(s)!, `${s.summary} (${who(graph, s, false)})`] as const);
  return [[`## Requirements in ${name}`], entries, `${runnerCommand()} requirements ${name}`];
}

/** A story's want and reason, its criteria with how each is verified, and the modules that satisfy it. */
export function storyLines(graph: Graph, story: Story): string[] {
  const out = [
    `## ${graph.nameOf.get(story)}: ${story.summary}`,
    `Want: ${story.want}`,
    `So that: ${story.so_that}`,
    who(graph, story),
    "",
    "### Criteria",
  ];
  out.push(...criteriaOf(graph, story).map((c) => `- ${graph.nameOf.get(c)}: ${c.summary} (${c.tag()})`));
  const modules = (graph.inn.get(story) ?? []).filter((m) =>
    (graph.edges.get(m) ?? []).some(([field, , target]) => field === "satisfies" && target === story),
  );
  out.push("", "### Satisfied by");
  out.push(...(modules.length ? modules.map((m) => `- ${graph.nameOf.get(m)}: ${m.summary}`) : ["(none)"]));
  return out;
}

function topRequirements(graph: Graph, prefix: string): string[] {
  const out = node(...topSpec(graph), prefix)[0];
  const loose = graph.objs.filter((c): c is Criterion => c instanceof Criterion && resolve(c.of) === null);
  if (loose.length && !prefix) {
    out.push("", `## Criteria in no story (${loose.length})`);
    out.push(...loose.map((c) => `- ${graph.nameOf.get(c)}: ${c.summary} (${c.tag()})`));
  }
  return out;
}

/** What `requirements [name|prefix] [prefix]` prints: the whole list or topics, one topic, feature, story or situation. */
export function requirementsView(graph: Graph, args: readonly string[]): string[] {
  if (!args.length) return requirementsListing(graph);
  const arg = args[0]!;
  const prefix = args[1] ?? "";
  const allTopics = topics(graph);
  const labels = shortNames(graph, allTopics);
  let matchedTopics = allTopics.filter((t) => labels.get(t) === arg);
  if (!matchedTopics.length) {
    matchedTopics = allTopics.filter(
      (t) => graph.nameOf.get(t) === arg || graph.nameOf.get(t)!.endsWith("." + arg),
    );
  }
  if (matchedTopics.length === 1) return topicLines(graph, matchedTopics[0]!);
  if (matchedTopics.length > 1) {
    return fail(`ambiguous topic: ${arg} (${matchedTopics.map((t) => labels.get(t)).join(", ")})`);
  }
  const named = graph.objs.filter((o) => graph.nameOf.get(o) === arg || graph.nameOf.get(o)!.endsWith("." + arg));
  const topPrefix = graph.objs.some(
    (f) => f instanceof Feature && resolve(f.parent) === null && graph.nameOf.get(f)!.startsWith(arg + "."),
  );
  if (!named.length && topPrefix) return topRequirements(graph, arg);
  const obj = graph.find(arg);
  if (obj instanceof Topic) return topicLines(graph, obj);
  if (obj instanceof Situation) return node(...situationSpec(graph, obj), prefix)[0];
  if (obj instanceof Feature) return node(...featureSpec(graph, obj), prefix)[0];
  if (obj instanceof Story) return storyLines(graph, obj);
  return fail(`not a requirement, topic or situation: ${arg}`);
}

export function governanceSpec(graph: Graph, project: Project, kind: GovernanceKind | null = null): Spec {
  const entries: Array<readonly [string, string]> = [];
  for (const o of graph.objs) {
    const name = graph.nameOf.get(o)!;
    if (o instanceof Standard && (kind === null || o.kind === kind)) entries.push([name, o.summary]);
    else if (o instanceof Placement && (kind === null || kind === GovernanceKind.LAYOUT)) entries.push([name, o.summary]);
    else if (o instanceof Rule && (kind === null || o.governanceKind() === kind)) entries.push([name, o.summary]);
    else if ((o instanceof Generated || o instanceof Document) && kind === null) entries.push([name, `[${o.path}] ${o.summary}`]);
  }
  const title = `# ${project.name}: governance${kind ? ` (${kind.value})` : ""}`;
  const command = `${runnerCommand()} governance${kind ? ` ${kind.value}` : ""}`;
  return [[title], entries, command];
}

export function classSpec(graph: Graph, cls: typeof KnowledgeObject): Spec {
  const entries = graph.objs.filter((o) => o instanceof cls).map((o) => [graph.nameOf.get(o)!, o.summary] as const);
  return [[`## ${cls.name}`], entries, `${runnerCommand()} list ${cls.name}`];
}

/** What rests directly on `start`, each with the fields that hold the reference and how many rest on it. */
export function chainSpec(graph: Graph, start: KnowledgeObject): Spec {
  const entries: Array<readonly [string, string]> = [];
  for (const dep of graph.inn.get(start) ?? []) {
    const fields = [...new Set((graph.edges.get(dep) ?? []).filter(([, , t]) => t === start).map(([k]) => k))].join(",");
    entries.push([graph.nameOf.get(dep)!, `${dep.summary} (via ${fields}; ${(graph.inn.get(dep) ?? []).length} rest on it)`]);
  }
  const name = graph.nameOf.get(start)!;
  return [[`## ${name}: ${start.summary}`], entries, `${runnerCommand()} chain ${name}`];
}

/** Everything resting on `start`, directly or not, each with its distance. */
export function dependentsSpec(graph: Graph, start: KnowledgeObject): Spec {
  const seen = new Set<KnowledgeObject>([start]);
  const queue: Array<[KnowledgeObject, number]> = [[start, 0]];
  const entries: Array<readonly [string, string]> = [];
  while (queue.length) {
    const [obj, distance] = queue.shift()!;
    const deps = [...(graph.inn.get(obj) ?? [])].sort((a, b) => cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!));
    for (const dep of deps) {
      if (!seen.has(dep)) {
        seen.add(dep);
        queue.push([dep, distance + 1]);
        entries.push([graph.nameOf.get(dep)!, `${dep.summary} (distance ${distance + 1})`]);
      }
    }
  }
  const name = graph.nameOf.get(start)!;
  return [[`## Dependents of ${name}`], entries, `${runnerCommand()} dependents ${name}`];
}
