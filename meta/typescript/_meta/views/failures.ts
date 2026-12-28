/** Failures grouped by kind: one line per message template, and a kind opened as a folded name tree. */

import { NODE_LIMIT } from "../core/runtime.ts";
import { charLength, cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { node as treeNode } from "./tree.ts";

const PATH = /(?<![\w./-])(?:[\w.-]+\/)+[\w./:-]+|\b[\w-]+\.(?:py|ts|md|txt|json|yaml|yml|toml)\b/g;
const NUMBER = /(?<![A-Za-z0-9_])\d+(?![A-Za-z0-9_])/g;
const CLASSES = /\(<n> [A-Z][A-Za-z]+(?:, <n> [A-Z][A-Za-z]+)*\)/g;

export class Group {
  readonly index: number;
  readonly message: string;
  readonly items: ReadonlyArray<readonly [string, string]>;

  constructor(index: number, message: string, items: ReadonlyArray<readonly [string, string]>) {
    this.index = index;
    this.message = message;
    this.items = items;
  }

  get count(): number {
    return this.items.length;
  }

  /** Up to three distinct object names in the group. */
  names(): string[] {
    return [...new Set(this.items.map(([subject]) => subject))].sort(cmpStr).slice(0, 3);
  }
}

function normalize(problem: string, names: readonly string[]): string {
  let text = problem;
  for (const name of names) if (text.includes(name)) text = text.split(name).join("<name>");
  return text.replace(PATH, "<path>").replace(NUMBER, "<n>").replace(CLASSES, "(<classes>)");
}

/** Failures grouped by message template, most frequent first, then by message. */
export function failureGroups(graph: Graph, found: ReadonlyArray<readonly [string, string]>): Group[] {
  const names = [...graph.nameOf.values()].sort((a, b) => b.length - a.length);
  const grouped = new Map<string, Array<readonly [string, string]>>();
  for (const [subject, problem] of found) {
    const key = normalize(problem, names);
    grouped.set(key, [...(grouped.get(key) ?? []), [subject, problem]]);
  }
  return [...grouped]
    .sort((a, b) => b[1].length - a[1].length || cmpStr(a[0], b[0]))
    // a kind of one has nothing to generalise, so its message keeps its names and numbers
    .map(([message, items], i) => new Group(i + 1, items.length === 1 ? items[0]![1] : message, items));
}

/** One line: its number, count, message and up to three names. */
export function groupLine(group: Group, bullet = false): string {
  const names = group.names();
  const tail = names.length ? ` (first: ${names.join(", ")})` : "";
  const line =
    group.count === 1
      ? `${group.index}. ${group.message} (${names[0]})`
      : `${group.index}. ${group.count} ${group.message}${tail}`;
  return bullet ? `- ${line}` : line;
}

export function header(groups: readonly Group[], total: number, cmd: string): string {
  const noun = groups.length === 1 ? "kind" : "kinds";
  return `${total} failing in ${groups.length} ${noun}; \`${cmd} check <n>\` opens one.`;
}

function fits(lines: readonly string[]): boolean {
  return charLength(lines.join("\n")) <= NODE_LIMIT;
}

/** What `check` prints: the plain list while it fits, otherwise one line per failure kind. */
export function checkText(
  graph: Graph,
  found: ReadonlyArray<readonly [string, string]>,
  warned: ReadonlyArray<readonly [string, string]>,
  cmd: string,
  closing: readonly string[],
): string {
  const plain = [
    ...found.map(([subject, problem]) => `${subject}: ${problem}`),
    ...warned.map(([subject, note]) => `warning: ${subject}: ${note}`),
    ...closing,
  ];
  if (fits(plain)) return plain.length ? plain.join("\n") : "clean";
  const groups = failureGroups(graph, found);
  const lines = groups.length ? [header(groups, found.length, cmd), ...groups.map((group) => groupLine(group))] : [];
  let warningLines = warned.map(([subject, note]) => `warning: ${subject}: ${note}`);
  if (!fits([...lines, ...warningLines, ...closing])) {
    warningLines = failureGroups(graph, warned).map((group) => `warning: ${groupLine(group)}`);
  }
  return [...lines, ...warningLines, ...closing].join("\n");
}

/** A failure kind in full, folded as a name tree like other listings. */
export function kindLines(graph: Graph, group: Group, cmd: string, prefix = ""): string[] {
  const heading = [`## ${group.count} ${group.message}`];
  const entries = group.items.map(([subject, problem]) => [subject, problem] as const);
  return treeNode(heading, entries, `${cmd} check ${group.index}`, prefix)[0];
}
