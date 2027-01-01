/** What excuses a rule's finding: whitelist validation and the soft limit warnings. */

import { globMatch } from "../core/files.ts";
import { DESIGN_FAULT, runnerCommand } from "../core/runtime.ts";
import { resolve } from "../core/model.ts";
import { cmpStr } from "../core/text.ts";
import { Decision, type ReasonItem } from "../schema/architecture.ts";

export function whitelistHit(filePath: string, target: string): boolean {
  if (target.includes("*") || target.includes("?") || target.includes("[")) {
    return globMatch(filePath, target);
  }
  return filePath === target;
}

/** A whitelisted target passes only under a `Decision` that the thing is right as it is, and fails when stale. */
export function validateWhitelist(
  active: Set<string>,
  whitelist: Record<string, ReasonItem>,
): [string[], Set<string>] {
  const found: string[] = [];
  const validExempt = new Set<string>();
  for (const target of Object.keys(whitelist).sort(cmpStr)) {
    const resolved = resolve(whitelist[target]);
    if (!(resolved instanceof Decision)) {
      found.push(`whitelist for ${target} must reference a Decision`);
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
  warnLimit: number,
  maxLimit: number | null,
  whitelist: Record<string, ReasonItem>,
  overMsg: (target: string, count: number, limit: number) => string,
): string[] {
  const long = new Set(
    hits.filter(([, n]) => n > warnLimit || (maxLimit !== null && n > maxLimit)).map(([t]) => t),
  );
  const [found, validExempt] = validateWhitelist(long, whitelist);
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

/** The soft limit only: what passes the maximum unnoticed, and what passes the soft one under no Decision. */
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
  const sorted = [...hits].sort((a, b) => b[1] - a[1] || cmpStr(a[0], b[0]));
  for (const [target, count] of sorted) {
    if (count <= warnThreshold) continue;
    if (Object.prototype.hasOwnProperty.call(whitelist, target) && resolve(whitelist[target]) instanceof Decision) {
      continue;
    }
    if (maxLimit !== null && count > maxLimit) continue;
    soft.push([target, count]);
  }
  if (!soft.length) return [];
  const noun = soft.length === 1 ? singular : plural;
  const worst = soft
    .slice(0, 3)
    .map(([t, n]) => `${t} (${n})`)
    .join(", ");
  return [
    `${soft.length} ${noun} over ${warnThreshold} ${unit}, worst: ${worst}. ${DESIGN_FAULT} ` +
      `Run \`${runnerCommand()} guide over_limit\``,
  ];
}
