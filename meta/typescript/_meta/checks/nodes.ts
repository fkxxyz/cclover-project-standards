/**
 * Every agent-facing node the graph prints must fit NODE_LIMIT characters. The check walks the same specs the commands
 * print, and fails once per kind of node, with how many are over and the three worst with their sizes and commands.
 */

import { Element } from "../core/element.ts";
import { projectFiles } from "../core/files.ts";
import { KnowledgeObject, Relation, classes } from "../core/model.ts";
import { NODE_LIMIT, Project, runnerCommand } from "../core/runtime.ts";
import { charLength, cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { Guide, guideName, sectionNumbers, sectionsOf, unprintable } from "../schema/documents.ts";
import { Topic } from "../schema/architecture.ts";
import { GOVERNANCE_KIND_LIST, GovernanceKind } from "../schema/governance.ts";
import { Feature, Situation, Story } from "../schema/requirements.ts";
import * as areas from "../views/areas.ts";
import { RELATIONS, describeTypes, showField, showView, typeGroups } from "../views/inspect.ts";
import * as queries from "../views/queries.ts";
import { node as treeNode } from "../views/tree.ts";

type Measured = [kind: string, command: string, text: string];

function* walk(kind: string, spec: queries.Spec, prefix = ""): Generator<Measured> {
  const [heading, entries, command] = spec;
  const [lines, groups] = treeNode(heading, entries, command, prefix);
  yield [kind, `${command} ${prefix}`.trimEnd(), lines.join("\n")];
  for (const child of groups) yield* walk(kind, spec, child);
}

function byName<T extends { name: string }>(items: readonly T[]): T[] {
  return [...items].sort((a, b) => cmpStr(a.name, b.name));
}

function* moduleNodes(graph: Graph): Generator<Measured> {
  const cmd = runnerCommand();
  for (const area of graph.modules) {
    const name = graph.nameOf.get(area)!;
    const node = areas.nodeOf(graph, area);
    yield ["module", `${cmd} area ${name}`, node.lines().join("\n")];
    if (sectionsOf(area).length && !unprintable(area).length) {
      yield ["module", `${cmd} area ${name} guide`, areas.moduleGuideLines(graph, area).join("\n")];
      for (const [section, number] of sectionNumbers(area)) {
        if (section.opens) {
          yield ["module", `${cmd} area ${name} guide.${number}`, areas.moduleGuideLines(graph, area, number).join("\n")];
        }
      }
    }
    for (const number of node.numbers()) {
      yield ["module", `${cmd} area ${name} ${number}`, areas.childLines(node, number).join("\n")];
    }
    const held = [...new Set(graph.members(area).map((o) => o.constructor as typeof KnowledgeObject))];
    for (const cls of byName(held)) yield* walk("listing", areas.classSpec(graph, cls, area));
  }
}

function* whereNodes(graph: Graph): Generator<Measured> {
  const cmd = runnerCommand();
  for (const path of projectFiles()) {
    if (graph.owner(path) === null) continue;
    const { matched } = areas.whereParts(graph, path);
    yield ["where", `${cmd} where ${path}`, areas.whereLines(graph, path).join("\n")];
    for (const rule of matched) {
      const name = graph.nameOf.get(rule)!;
      const [lines, folded] = showView(graph, rule);
      yield ["show", `${cmd} show ${name}`, lines.join("\n")];
      for (const field of folded) {
        yield ["show", `${cmd} show ${name} ${field}`, showField(graph, rule, field).join("\n")];
      }
    }
  }
}

function* listingNodes(graph: Graph): Generator<Measured> {
  for (const cls of byName(classes())) {
    if (graph.objs.some((o) => o instanceof cls)) yield* walk("listing", queries.classSpec(graph, cls));
  }
  const systemClasses = [...new Set(graph.systemMembers().map((o) => o.constructor as typeof KnowledgeObject))];
  for (const cls of byName(systemClasses)) yield* walk("listing", areas.classSpec(graph, cls));
}

function* requirementNodes(graph: Graph): Generator<Measured> {
  const cmd = runnerCommand();
  yield ["requirements", `${cmd} requirements`, queries.requirementsListing(graph).join("\n")];
  for (const obj of graph.objs) {
    if (obj instanceof Topic) {
      yield ["requirements", `${cmd} requirements ${graph.nameOf.get(obj)}`, queries.topicLines(graph, obj).join("\n")];
    } else if (obj instanceof Feature) yield* walk("requirements", queries.featureSpec(graph, obj));
    else if (obj instanceof Situation) yield* walk("requirements", queries.situationSpec(graph, obj));
    else if (obj instanceof Story) {
      yield ["requirements", `${cmd} requirements ${graph.nameOf.get(obj)}`, queries.storyLines(graph, obj).join("\n")];
    }
  }
}

function* typeNodes(): Generator<Measured> {
  const cmd = runnerCommand();
  yield ["types", `${cmd} types`, describeTypes()];
  for (const group of [...typeGroups().keys(), RELATIONS].sort(cmpStr)) {
    yield ["types", `${cmd} types ${group}`, describeTypes(group)];
  }
  for (const cls of byName(classes())) yield ["types", `${cmd} types ${cls.name}`, describeTypes(cls.name)];
  for (const element of byName(Element.classes())) {
    yield ["types", `${cmd} types ${element.name}`, describeTypes(element.name)];
  }
  for (const key of Object.keys(Relation)) {
    const name = key.toLowerCase();
    yield ["types", `${cmd} types ${name}`, describeTypes(name)];
  }
}

function* governanceNodes(graph: Graph, project: Project): Generator<Measured> {
  for (const kind of [null, ...GOVERNANCE_KIND_LIST] as Array<GovernanceKind | null>) {
    yield* walk("governance", queries.governanceSpec(graph, project, kind));
  }
}

function* graphNodes(graph: Graph): Generator<Measured> {
  for (const obj of graph.objs) {
    if ((graph.inn.get(obj) ?? []).length === 0) continue;
    yield* walk("chain", queries.chainSpec(graph, obj));
  }
}

function* guideNodes(graph: Graph): Generator<Measured> {
  const cmd = runnerCommand();
  for (const guide of graph.objs) {
    if (!(guide instanceof Guide) || unprintable(guide).length) continue; // an unprintable guide is failed by its own check
    const name = guideName(guide);
    yield ["guide", `${cmd} guide ${name}`, guide.markdown()];
    for (const [section, number] of sectionNumbers(guide)) {
      if (section.opens) yield ["guide", `${cmd} guide ${name} ${number}`, guide.markdown(number)];
    }
  }
}

/** Every node the commands print, except the briefing, which `evaluate` measures with its health. */
export function* nodeNodes(graph: Graph, project: Project): Generator<Measured> {
  yield* moduleNodes(graph);
  yield* whereNodes(graph);
  yield* listingNodes(graph);
  yield* requirementNodes(graph);
  yield* typeNodes();
  yield* governanceNodes(graph, project);
  yield* graphNodes(graph);
  yield* guideNodes(graph);
}

/** One failure per kind of node over NODE_LIMIT: how many are over, and the three largest with sizes and commands. */
export function nodeProblems(graph: Graph, project: Project): Array<[string, string]> {
  const over = new Map<string, Map<string, number>>();
  for (const [kind, command, text] of nodeNodes(graph, project)) {
    const size = charLength(text);
    if (size > NODE_LIMIT) {
      const byCommand = over.get(kind) ?? new Map<string, number>();
      byCommand.set(command, size);
      over.set(kind, byCommand);
    }
  }
  const found: Array<[string, string]> = [];
  const cmd = runnerCommand();
  for (const kind of [...over.keys()].sort(cmpStr)) {
    const byCommand = over.get(kind)!;
    const worst = [...byCommand]
      .sort((a, b) => b[1] - a[1] || cmpStr(a[0], b[0]))
      .slice(0, 3)
      .map(([command, size]) => `\`${command}\` (${size})`);
    found.push([
      `${kind} node`,
      `${byCommand.size} over ${NODE_LIMIT} characters; worst: ${worst.join(", ")}; run \`${cmd} guide over_limit\``,
    ]);
  }
  return found;
}
