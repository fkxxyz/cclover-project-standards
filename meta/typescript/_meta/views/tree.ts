/** The one way every flat set of named objects is printed: a one-line listing that groups by name segments when it would not fit a node. */

import { NODE_LIMIT } from "../core/runtime.ts";
import { charLength, cmpStr } from "../core/text.ts";

export type Entries = ReadonlyArray<readonly [string, string]>;

function under(entries: Entries, prefix: string): Array<[string, string]> {
  return entries
    .filter(([name]) => !prefix || name === prefix || name.startsWith(prefix + "."))
    .map(([name, text]) => [name, text] as [string, string])
    .sort((a, b) => cmpStr(a[0], b[0]));
}

/** The leading name segments every entry's parent shares: the lines are written relative to it. */
function baseOf(names: string[]): string {
  if (!names.length) return "";
  const parents = names.map((name) => name.split(".").slice(0, -1));
  const shortest = Math.min(...parents.map((p) => p.length));
  const common: string[] = [];
  for (let i = 0; i < shortest; i++) {
    const segment = parents[0]![i]!;
    if (parents.some((p) => p[i] !== segment)) break;
    common.push(segment);
  }
  return common.join(".");
}

function relative(name: string, base: string): string {
  return base && name.startsWith(base + ".") ? name.slice(base.length + 1) : name;
}

function joined(base: string, segment: string): string {
  return base ? `${base}.${segment}` : segment;
}

/** The shortest dotted suffix of each object's name that no other object in `objs` shares. */
export function shortNames(graph: { nameOf: ReadonlyMap<any, string> }, objs: readonly any[]): Map<any, string> {
  const names = new Map<any, string>(objs.map((o) => [o, graph.nameOf.get(o)!]));
  const out = new Map<any, string>();
  for (const obj of objs) {
    const parts = names.get(obj)!.split(".");
    let chosen = names.get(obj)!;
    for (let k = 1; k <= parts.length; k++) {
      const candidate = parts.slice(-k).join(".");
      const shared = objs.some((other) => {
        if (other === obj) return false;
        const name = names.get(other)!;
        return name === candidate || name.endsWith("." + candidate);
      });
      if (!shared) {
        chosen = candidate;
        break;
      }
    }
    out.set(obj, chosen);
  }
  return out;
}

/** The shortest dotted suffix of an object's name that `find` accepts for it, or its full name. */
export function acceptedName(
  graph: { nameOf: ReadonlyMap<any, string>; matches(name: string): any[] },
  obj: any,
): string {
  const full = graph.nameOf.get(obj)!;
  const parts = full.split(".");
  for (let k = 1; k <= parts.length; k++) {
    const candidate = parts.slice(-k).join(".");
    const hits = graph.matches(candidate);
    if (hits.length === 1 && hits[0] === obj) return candidate;
  }
  return full;
}

/**
 * The printed lines of a listing under `prefix`, and the prefixes it groups into. One line each:
 * `- <name relative to the base the names share>: <text>`, the base printed after the heading. When the lines would not
 * fit NODE_LIMIT, the heading states the command once and each deeper group becomes one line with its count. A group
 * that cannot be split is printed whole, so the check fails on it.
 */
export function node(
  heading: readonly string[],
  entries: Entries,
  command: string,
  prefix = "",
): [string[], string[]] {
  const items = under(entries, prefix);
  const base = baseOf(items.map(([name]) => name));
  const head = [heading[0]! + (base ? ` (names under ${base})` : ""), ...heading.slice(1)];
  if (!items.length) return [[...head, "(none)"], []];
  const lines = items.map(([name, text]) => [relative(name, base), text] as [string, string]);
  const whole = [...head, ...lines.map(([rel, text]) => `- ${rel}: ${text}`)];
  const groups = [...new Set(lines.filter(([rel]) => rel.includes(".")).map(([rel]) => rel.split(".")[0]!))].sort(cmpStr);
  if (charLength(whole.join("\n")) <= NODE_LIMIT || !groups.length) return [whole, []];
  const groupPrefix = base ? `${base}.` : "";
  const groupedHead = [
    heading[0]! + (base ? ` (names under ${base})` : "") + `, open each with \`${command} ${groupPrefix}<group>\``,
    ...heading.slice(1),
  ];
  const leaves = lines.filter(([rel]) => !rel.includes(".")).map(([rel, text]) => `- ${rel}: ${text}`);
  const opens = groups.map((segment) => {
    const count = lines.filter(([rel]) => rel.split(".")[0] === segment).length;
    return `- ${segment} (${count})`;
  });
  return [[...groupedHead, ...leaves, ...opens], groups.map((segment) => joined(base, segment))];
}

/** The printed lines of `node`. */
export function listing(heading: readonly string[], entries: Entries, command: string, prefix = ""): string[] {
  return node(heading, entries, command, prefix)[0];
}
