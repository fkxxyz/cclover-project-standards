/** What excuses a rule's finding: whitelist validation, the size ratchet and limit warnings. */

import { globMatch } from "../core/files.ts";
import { KnowledgeObject, RESTS_ON, Relation, resolve, type Names, type Ref } from "../core/model.ts";
import { cmpStr } from "../core/text.ts";
import { Element, showItem } from "../core/element.ts";
import { field, type SchemaRecord } from "../core/fields.ts";
import { Debt, Decision, type ReasonItem } from "../schema/architecture.ts";

export class Oversize extends Element {
  static {
    Element.register(this);
  }
  static override readonly doc =
    "A file's size debt: the Debt that carries it, and the exact line count carried.";
  static override readonly relations: Record<string, Relation> = { debt: RESTS_ON };
  static override readonly ownSchema: SchemaRecord = {
    debt: field<Ref<KnowledgeObject>>(),
    lines: field<number>(),
  };

  readonly debt: Ref<KnowledgeObject>;
  readonly lines: number;

  constructor(
    debtOrInit: Ref<KnowledgeObject> | { debt: Ref<KnowledgeObject>; lines: number },
    lines?: number,
  ) {
    super();
    const init =
      debtOrInit instanceof KnowledgeObject || typeof debtOrInit !== "object"
        ? { debt: debtOrInit, lines }
        : debtOrInit;
    if (init.lines === undefined) throw new TypeError("Oversize missing required argument: 'lines'");
    this.debt = init.debt;
    this.lines = init.lines;
  }

  override shown(names: Names): string {
    return `${this.lines} lines, ${showItem(names, this.debt)}`;
  }
}

export function whitelistHit(filePath: string, target: string): boolean {
  if (target.includes("*") || target.includes("?") || target.includes("[")) {
    return globMatch(filePath, target);
  }
  return filePath === target;
}

export function validateWhitelist(
  active: Set<string>,
  whitelist: Record<string, ReasonItem>,
): [string[], Set<string>] {
  const found: string[] = [];
  const validExempt = new Set<string>();
  for (const target of Object.keys(whitelist).sort(cmpStr)) {
    const resolved = resolve(whitelist[target]);
    if (!(resolved instanceof Decision) && !(resolved instanceof Debt)) {
      found.push(`whitelist for ${target} must reference a Decision or Debt`);
      continue;
    }
    let hit = false;
    for (const p of active) {
      if (whitelistHit(p, target)) {
        validExempt.add(p);
        hit = true;
      }
    }
    if (!hit) {
      found.push(`whitelist for ${target} is stale`);
    }
  }
  return [found, validExempt];
}

export function checkLimit(
  hits: Array<[string, number]>,
  maxLimit: number | null,
  whitelist: Record<string, ReasonItem>,
  overMsg: (target: string, count: number, limit: number) => string,
): string[] {
  const [found, validExempt] = validateWhitelist(new Set(hits.map(([t]) => t)), whitelist);
  if (maxLimit !== null) {
    const over = hits
      .filter(([t, n]) => n > maxLimit && !validExempt.has(t))
      .sort((a, b) => b[1] - a[1] || cmpStr(a[0], b[0]));
    for (const [target, count] of over) {
      found.push(overMsg(target, count, maxLimit));
    }
  }
  return found;
}

// A Decision excuses a file as it stands, while a Debt holds its file at exactly the count it records.
export function checkRatchet(
  counts: Map<string, number>,
  warnLines: number,
  maxLines: number | null,
  whitelist: Record<string, ReasonItem | Oversize>,
): string[] {
  const carried: Array<[string, unknown]> = [];
  const decided: Record<string, ReasonItem> = {};
  for (const [target, entry] of Object.entries(whitelist)) {
    if (entry instanceof Oversize || resolve(entry) instanceof Debt) carried.push([target, entry]);
    else decided[target] = entry;
  }
  const long = [...counts].filter(([, n]) => n > warnLines || (maxLines !== null && n > maxLines)).map(([p]) => p);
  const [found, excused] = validateWhitelist(new Set(long), decided);
  for (const [target, entry] of carried.sort((a, b) => cmpStr(a[0], b[0]))) {
    const n = counts.get(target);
    if (entry instanceof Oversize && !(resolve(entry.debt) instanceof Debt)) {
      found.push(`whitelist for ${target} puts no Debt in Oversize: a Decision excuses a file bare`);
    } else if (n === undefined) {
      found.push(
        /[*?]/.test(target)
          ? `whitelist for ${target} is a glob: a Debt entry carries one file`
          : `whitelist for ${target} is stale`,
      );
    } else if (maxLines === null || n <= maxLines) {
      found.push(`${target} has ${n} lines, within the maximum: remove its whitelist entry`);
    } else if (!(entry instanceof Oversize) || !Number.isInteger(entry.lines)) {
      found.push(`whitelist for ${target} must record the lines its Debt carries: Oversize(debt, ${n})`);
    } else {
      excused.add(target);
      if (n > entry.lines) {
        found.push(
          `${target} has ${n} lines, over the ${entry.lines} its Debt carries: split it by responsibility, do not raise the number`,
        );
      } else if (n < entry.lines) {
        found.push(
          `${target} has ${n} lines, under the ${entry.lines} its Debt carries: record ${n} so it cannot grow back`,
        );
      }
    }
  }
  if (maxLines !== null) {
    for (const [target, n] of [...counts].sort((a, b) => b[1] - a[1] || cmpStr(a[0], b[0]))) {
      if (n > maxLines && !excused.has(target)) {
        found.push(
          `${target} has ${n} lines, over ${maxLines}: split it, or whitelist it with a Decision that the size is right or as Oversize(debt, ${n})`,
        );
      }
    }
  }
  return found;
}

export function warnOverLimit(
  hits: Array<[string, number]>,
  warnThreshold: number,
  maxLimit: number | null,
  whitelist: Record<string, ReasonItem>,
  singular: string,
  plural: string,
  unit: string,
): string[] {
  const soft: Array<[string, number]> = [];
  const debtItems: Array<[string, number]> = [];
  const sorted = [...hits].sort((a, b) => b[1] - a[1] || cmpStr(a[0], b[0]));
  for (const [target, count] of sorted) {
    if (count <= warnThreshold) continue;
    if (Object.prototype.hasOwnProperty.call(whitelist, target)) {
      const resolved = resolve(whitelist[target]);
      if (resolved instanceof Decision) continue;
      if (resolved instanceof Debt) {
        debtItems.push([target, count]);
        continue;
      }
    }
    if (maxLimit !== null && count > maxLimit) continue;
    soft.push([target, count]);
  }
  const out: string[] = [];
  if (soft.length) {
    const noun = soft.length === 1 ? singular : plural;
    const worst = soft
      .slice(0, 3)
      .map(([t, n]) => `${t} (${n})`)
      .join(", ");
    out.push(`${soft.length} ${noun} over ${warnThreshold} ${unit}, worst: ${worst}`);
  }
  if (debtItems.length) {
    const noun = debtItems.length === 1 ? singular : plural;
    const worst = debtItems
      .slice(0, 3)
      .map(([t, n]) => `${t} (${n})`)
      .join(", ");
    out.push(`${debtItems.length} Debt-whitelisted ${noun} over ${warnThreshold} ${unit}, worst: ${worst}`);
  }
  return out;
}
