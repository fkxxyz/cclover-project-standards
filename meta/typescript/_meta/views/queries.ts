/** The requirements tree, the governance view and the chain of what rests on an object. */

import { KnowledgeObject, many, resolve } from "../core/model.ts";
import { fail } from "../core/node.ts";
import { Project } from "../core/runtime.ts";
import { cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { Document, Generated } from "../schema/documents.ts";
import { GovernanceKind, Placement, Rule, Standard } from "../schema/governance.ts";
import { Agent, Criterion, Feature, Situation, Story } from "../schema/requirements.ts";
import { objectLine } from "./areas.ts";

export function requirementTree(graph: Graph, situation: KnowledgeObject | null = null): string[] {
  if (situation !== null && !(situation instanceof Situation)) {
    fail(`not a situation: ${graph.nameOf.get(situation)}`);
  }

  const kids = <T extends KnowledgeObject>(
    cls: abstract new (init: any) => T,
    attr: string,
    owner: KnowledgeObject,
  ): T[] =>
    graph.objs.filter(
      (o): o is T => o instanceof cls && resolve((o as unknown as Record<string, unknown>)[attr]) === owner,
    );

  const renderStory = (s: Story, indent: string): string[] => {
    const users = many(s.user)
      .map(resolve)
      .filter((u): u is KnowledgeObject => u instanceof KnowledgeObject);
    const agents = many(s.agent)
      .map(resolve)
      .filter((a): a is KnowledgeObject => a instanceof KnowledgeObject);
    let who: string;
    if (users.length && agents.length) {
      who = `${users.map((u) => graph.nameOf.get(u)).join(", ")} or ${agents.map((a) => graph.nameOf.get(a)).join(", ")}`;
    } else if (agents.length) {
      const acts: KnowledgeObject[] = [];
      const seen = new Set<KnowledgeObject>();
      for (const a of agents) {
        if (a instanceof Agent) {
          for (const rawU of many(a.acts_for)) {
            const u = resolve(rawU);
            if (u instanceof KnowledgeObject && !seen.has(u)) {
              seen.add(u);
              acts.push(u);
            }
          }
        }
      }
      who = `${agents.map((a) => graph.nameOf.get(a)).join(", ")} for ${acts.map((u) => graph.nameOf.get(u)).join(", ")}`;
    } else {
      who = users.map((u) => graph.nameOf.get(u)).join(", ");
    }
    const sit = resolve(s.situation);
    const where = sit instanceof KnowledgeObject ? `; in ${graph.nameOf.get(sit)}` : "";
    const lines = [`${indent}- ${graph.nameOf.get(s)}: ${s.summary} (as ${who}${where})`];
    for (const c of kids(Criterion, "of", s)) {
      lines.push(`${indent}  ${objectLine(graph, c)}`);
    }
    return lines;
  };

  const renderFeature = (f: Feature, indent: string): string[] => {
    const stories = kids(Story, "of", f).filter(
      (x) => situation === null || resolve(x.situation) === situation,
    );
    const below = kids(Feature, "parent", f).flatMap((sub) => renderFeature(sub, indent + "  "));
    if (situation !== null && !stories.length && !below.length) return [];
    return [
      `${indent}${objectLine(graph, f)}`,
      ...stories.flatMap((x) => renderStory(x, indent + "  ")),
      ...below,
    ];
  };

  const out: string[] = [`## Requirements${situation ? " in " + graph.nameOf.get(situation) : ""}`];
  for (const f of graph.objs) {
    if (f instanceof Feature && resolve(f.parent) === null) {
      out.push(...renderFeature(f, ""));
    }
  }
  const loose = graph.objs.filter((c): c is Criterion => c instanceof Criterion && resolve(c.of) === null);
  if (loose.length && situation === null) {
    out.push("", "## Criteria in no story", ...loose.map((c) => objectLine(graph, c)));
  }
  return out;
}

export function governanceView(graph: Graph, project: Project, kind: GovernanceKind | null = null): string[] {
  const title = `# ${project.name}: governance${kind ? ` (${kind.value})` : ""}`;
  const out: string[] = [title];
  const standards = graph.objs.filter(
    (o): o is Standard => o instanceof Standard && (kind === null || o.kind === kind),
  );
  const placements = graph.objs.filter(
    (o): o is Placement => o instanceof Placement && (kind === null || kind === GovernanceKind.LAYOUT),
  );
  const rules = graph.objs.filter(
    (o): o is Rule =>
      o instanceof Rule && (kind === null || o.governanceKind() === kind),
  );
  const managed = graph.objs.filter(
    (o): o is Generated | Document => (o instanceof Generated || o instanceof Document) && kind === null,
  );
  if (standards.length) {
    out.push("", "## Standard");
    for (const o of standards) {
      out.push(objectLine(graph, o), `  ${o.rule}`);
    }
  }
  if (placements.length) {
    out.push("", "## Placement");
    for (const o of placements) {
      out.push(objectLine(graph, o));
      if (o.rule) out.push(`  ${o.rule}`);
    }
  }
  if (rules.length) {
    out.push("", "## Rule");
    for (const o of rules) {
      out.push(objectLine(graph, o));
    }
  }
  if (managed.length) {
    out.push("", "## Managed files");
    for (const o of managed) {
      out.push(`- ${graph.nameOf.get(o)} [${o.path}]: ${o.summary}`);
    }
  }
  if (out.length === 1) {
    out.push("(none)");
  }
  return out;
}

export function chainTree(graph: Graph, start: KnowledgeObject, depth: number): string[] {
  const out = [objectLine(graph, start).replace(/^- /, "")];
  const seen = new Set<KnowledgeObject>([start]);

  const walk = (obj: KnowledgeObject, level: number): void => {
    if (level === depth) return;
    const deps = [...(graph.inn.get(obj) ?? [])].sort((a, b) =>
      cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!),
    );
    for (const dep of deps) {
      if (seen.has(dep)) continue;
      seen.add(dep);
      const fieldSet = new Set<string>();
      for (const [k, , t] of graph.edges.get(dep) ?? []) {
        if (t === obj) fieldSet.add(k);
      }
      const fields = [...fieldSet].join(",");
      const codePoints = [...dep.summary];
      const summary = codePoints.length <= 90 ? dep.summary : codePoints.slice(0, 87).join("") + "...";
      out.push(`${"  ".repeat(level + 1)}${fields} <- ${graph.nameOf.get(dep)}: ${summary}`);
      walk(dep, level + 1);
    }
  };

  walk(start, 0);
  return out;
}

export function classListing(graph: Graph, cls: typeof KnowledgeObject): string[] {
  return [`## ${cls.name}`, ...graph.objs.filter((o) => o instanceof cls).map((o) => objectLine(graph, o))];
}

/** Everything resting on `start`, directly or not, each with its distance. */
export function dependentsList(graph: Graph, start: KnowledgeObject): string[] {
  const seen = new Set<KnowledgeObject>([start]);
  const queue: Array<[KnowledgeObject, number]> = [[start, 0]];
  const out: string[] = [`## Dependents of ${graph.nameOf.get(start)}`];
  while (queue.length) {
    const [obj, distance] = queue.shift()!;
    const deps = [...(graph.inn.get(obj) ?? [])].sort((a, b) => cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!));
    for (const dep of deps) {
      if (!seen.has(dep)) {
        seen.add(dep);
        queue.push([dep, distance + 1]);
        out.push(`${distance + 1} ${objectLine(graph, dep)}`);
      }
    }
  }
  return out;
}
