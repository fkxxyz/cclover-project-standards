/** Rules as the views print them: full entries with their why, one-line summaries, and groups under the requirements
 * they keep true. */

import { KnowledgeObject } from "../core/model.ts";
import { runnerCommand } from "../core/runtime.ts";
import { cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { Command } from "../schema/architecture.ts";
import { reached, text } from "./needs.ts";

export function entries(rules: readonly KnowledgeObject[]): string[] {
  const out: string[] = [];
  for (const obj of rules) {
    let lines = [...obj.entry()];
    if (obj instanceof Command) lines = [`[${obj.line}] ${lines[0]}`, ...lines.slice(1)];
    if (lines.length) out.push(`- ${lines[0]}`, ...lines.slice(1).map((line) => "  " + line));
  }
  return out;
}

/** A rule's one-line summary, with its why when it states one. */
export function ruleSummary(obj: KnowledgeObject): string {
  const why = (obj as { why?: unknown }).why;
  return typeof why === "string" && why.trim() ? `${obj.summary} — ${why}` : obj.summary;
}

/** Rules sharing one set of kept requirements, those sets sorted by requirement name, none last. */
function ruleGroups(
  graph: Graph,
  rules: readonly KnowledgeObject[],
): Array<[KnowledgeObject[], KnowledgeObject[]]> {
  const groups = new Map<string, [KnowledgeObject[], KnowledgeObject[]]>();
  for (const rule of rules) {
    const reqs = [...reached(graph, rule)].sort((a, b) =>
      cmpStr(graph.nameOf.get(a)!, graph.nameOf.get(b)!),
    );
    const key = reqs.map((r) => graph.nameOf.get(r)!).join("\0");
    const bucket = groups.get(key);
    if (bucket) bucket[1].push(rule);
    else groups.set(key, [reqs, [rule]]);
  }
  return [...groups.values()].sort((a, b) => {
    if (!a[0].length || !b[0].length) return Number(!a[0].length) - Number(!b[0].length);
    const left = a[0].map((r) => graph.nameOf.get(r)!);
    const right = b[0].map((r) => graph.nameOf.get(r)!);
    for (let i = 0; i < Math.min(left.length, right.length); i++) {
      const order = cmpStr(left[i]!, right[i]!);
      if (order) return order;
    }
    return left.length - right.length;
  });
}

/** Each rule once under the summaries of the requirements it keeps true, or in one last group reaching none. */
export function groupedRules(
  graph: Graph,
  rules: readonly KnowledgeObject[],
  folded: boolean,
): string[] {
  const out: string[] = [];
  for (const [reqs, group] of ruleGroups(graph, rules)) {
    if (!reqs.length) out.push(`- Rules that reach no requirement (${group.length})`);
    else out.push(`- ${reqs.map((req) => text(req)).join("; ")}`);
    if (folded) out.push(...group.map((r) => `  - ${graph.nameOf.get(r)}: ${ruleSummary(r)}`));
    else out.push(...entries(group).map((line) => "  " + line));
  }
  return out;
}

/** A section of rules: their full entries, or one line each with the command that shows it, when they would not fit. */
export function ruleLines(
  graph: Graph,
  rules: readonly KnowledgeObject[],
  heading: string,
  folded: boolean,
): string[] {
  if (!folded) return [`${heading} (${rules.length})`, ...entries(rules)];
  return [
    `${heading} (${rules.length}), open each with \`${runnerCommand()} show <name>\``,
    ...rules.map((r) => `- ${graph.nameOf.get(r)}: ${ruleSummary(r)}`),
  ];
}

/** The rules naming a file, under the requirements they keep true; `folded` prints one line per rule. */
export function rulesLines(
  graph: Graph,
  path: string,
  matched: readonly KnowledgeObject[],
  folded = false,
  prefix = "",
): string[] {
  const selected = matched.filter((r) => {
    if (!prefix) return true;
    const name = graph.nameOf.get(r)!;
    return name === prefix || name.startsWith(prefix + ".");
  });
  const heading = folded
    ? [`### Rules naming ${path}, open each with \`${runnerCommand()} show <name>\``]
    : [`### Rules naming ${path} (${selected.length})`];
  if (!selected.length) return [...heading, "(none)"];
  return [...heading, ...groupedRules(graph, selected, folded)];
}
