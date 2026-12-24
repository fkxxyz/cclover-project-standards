/** Runs every check, each object's own under a time limit. */

import { claimProblems, requirementProblems, undelivered } from "./claims.ts";
import { commandProblems } from "./commands.ts";
import { completeness, whereBudgetWarnings } from "./completeness.ts";
import { ownReason, reasonStructure, sharedReasons } from "./reasons.ts";
import { cycles, dependencyProblems, joinProblems, namingProblems, unattached } from "./shape.ts";
import { sharedGuideNames, writingProblems } from "./writing.ts";
import { KnowledgeObject } from "../core/model.ts";
import { Project, evaluating } from "../core/runtime.ts";
import { cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { HelpCommand, runHelpTogether } from "../schema/architecture.ts";

/** [failures, sorted warnings] of the whole graph, giving each `check()` and `warn()` `limitSeconds`. */
export async function evaluate(
  graph: Graph,
  project: Project,
  limitSeconds: number | null,
  size: number,
): Promise<[Array<[string, string]>, Array<[string, string]>]> {
  return evaluating(graph, project, async () => {
    const found: Array<[string, string]> = [
      ...namingProblems(graph),
      ...dependencyProblems(graph),
      ...requirementProblems(graph),
      ...sharedGuideNames(graph),
      ...joinProblems(graph),
      ...unattached(graph),
      ...undelivered(graph),
    ];
    const [reasonFailed, warned] = reasonStructure(graph, project);
    found.push(...reasonFailed, ...sharedReasons(graph));
    await runHelpTogether(graph.objs.filter((o): o is HelpCommand => o instanceof HelpCommand), limitSeconds);
    for (const obj of graph.objs) {
      const [failed, noted] = await objectProblems(graph, project, obj, limitSeconds);
      found.push(...failed);
      warned.push(...noted);
    }
    found.push(...cycles(graph), ...completeness(graph, project, size));
    warned.push(...whereBudgetWarnings(graph, project));
    warned.sort((a, b) => cmpStr(a[0], b[0]) || cmpStr(a[1], b[1]));
    return [found, warned];
  });
}

async function objectProblems(
  graph: Graph,
  project: Project,
  obj: KnowledgeObject,
  limitSeconds: number | null,
): Promise<[Array<[string, string]>, Array<[string, string]>]> {
  const name = graph.nameOf.get(obj)!;
  const found: Array<[string, string]> = writingProblems(obj).map((p) => [name, p]);
  const warned: Array<[string, string]> = [];
  const [checked] = await callWithin(obj, "check", limitSeconds);
  for (const p of checked) found.push([name, p]);
  const [items, raised] = await callWithin(obj, "warn", limitSeconds);
  for (const p of items) (raised ? found : warned).push([name, p]);
  found.push(...claimProblems(graph, obj));
  found.push(...ownReason(graph, obj));
  for (const p of commandProblems(graph, project, obj)) found.push([name, p]);
  if ((obj.constructor as typeof KnowledgeObject).collect && !graph.inn.get(obj)?.length) {
    found.push([name, "nothing references it, so it leaves (Git keeps it)"]);
  }
  return [found, warned];
}

async function callWithin(
  obj: KnowledgeObject,
  method: "check" | "warn",
  limitSeconds: number | null,
): Promise<[string[], boolean]> {
  const call = async (): Promise<[string[], boolean]> => {
    try {
      const res = await obj[method]();
      return [[...res], false];
    } catch (err: unknown) {
      const e = err as { constructor?: { name?: string }; message?: string };
      const eName = e?.constructor?.name ?? "Error";
      const eMsg = e?.message ?? String(err);
      return [[`${method} raised ${eName}: ${eMsg}`], true];
    }
  };
  if (limitSeconds === null) return call();
  let timer: ReturnType<typeof setTimeout> | undefined;
  const timeoutPromise = new Promise<[string[], boolean]>((resolveTimeout) => {
    timer = setTimeout(
      () => resolveTimeout([[`${method} exceeded ${Number(limitSeconds.toPrecision(6))} s`], true]),
      limitSeconds * 1000,
    );
  });
  try {
    return await Promise.race([call(), timeoutPromise]);
  } finally {
    if (timer !== undefined) clearTimeout(timer);
  }
}
