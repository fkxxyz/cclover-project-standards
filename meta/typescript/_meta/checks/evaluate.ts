/** Runs every check, each object's own under a time limit. */

import { claimProblems, requirementProblems, undelivered } from "./claims.ts";
import { commandProblems } from "./commands.ts";
import { completeness } from "./completeness.ts";
import { nodeProblems } from "./nodes.ts";
import { ownReason, reasonStructure, sharedReasons } from "./reasons.ts";
import { cycles, dependencyProblems, joinProblems, namingProblems, sequenceProblems, unattached } from "./shape.ts";
import { sharedGuideNames, writingProblems } from "./writing.ts";
import { KnowledgeObject } from "../core/model.ts";
import { DESIGN_FAULT, NODE_LIMIT, OVERRUNS, Project, evaluating } from "../core/runtime.ts";
import { charLength, cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { HelpCommand, runHelpTogether } from "../schema/architecture.ts";
import { briefingText, firstLayer } from "../views/briefing.ts";

/**
 * [failures, sorted warnings] of the whole graph, giving each `check()` and `warn()` `limitSeconds`. The briefing is
 * measured with the health it prints, so its failure is one more line in that health.
 */
export async function evaluate(
  graph: Graph,
  project: Project,
  limitSeconds: number | null,
): Promise<[Array<[string, string]>, Array<[string, string]>]> {
  return evaluating(graph, project, async () => {
    const found: Array<[string, string]> = [
      ...namingProblems(graph),
      ...dependencyProblems(graph),
      ...requirementProblems(graph),
      ...sharedGuideNames(graph),
      ...joinProblems(graph),
      ...unattached(graph),
      ...sequenceProblems(graph),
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
    found.push(...cycles(graph), ...completeness(graph), ...nodeProblems(graph, project));
    warned.sort((a, b) => cmpStr(a[0], b[0]) || cmpStr(a[1], b[1]));
    const layer = firstLayer(graph, project);
    if (charLength(briefingText(graph, layer, found, warned, project.command)) > NODE_LIMIT) {
      const probe = briefingText(graph, layer, [...found, ["briefing node", ""]], warned, project.command);
      found.push([
        "briefing node",
        `${charLength(probe)} characters, over ${NODE_LIMIT}: the goals, standards, areas, guides or health it prints are too long. ` +
          `${DESIGN_FAULT} Run \`${project.command} guide over_limit\``,
      ]);
    }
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
  const record = (list: Array<[string, string]>, problem: string, overran: boolean) => {
    const failure: [string, string] = [name, problem];
    if (overran) OVERRUNS.add(failure);
    list.push(failure);
  };
  const [checked, , checkOverran] = await callWithin(obj, "check", limitSeconds);
  for (const p of checked) record(found, p, checkOverran);
  const [items, raised, warnOverran] = await callWithin(obj, "warn", limitSeconds);
  for (const p of items) record(raised ? found : warned, p, warnOverran);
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
): Promise<[string[], boolean, boolean]> {
  const call = async (): Promise<[string[], boolean, boolean]> => {
    try {
      const res = await obj[method]();
      return [[...res], false, false];
    } catch (err: unknown) {
      const e = err as { constructor?: { name?: string }; message?: string };
      const eName = e?.constructor?.name ?? "Error";
      const eMsg = e?.message ?? String(err);
      return [[`${method} raised ${eName}: ${eMsg}`], true, false];
    }
  };
  if (limitSeconds === null) return call();
  let timer: ReturnType<typeof setTimeout> | undefined;
  const timeoutPromise = new Promise<[string[], boolean, boolean]>((resolveTimeout) => {
    timer = setTimeout(
      () => resolveTimeout([[`${method} exceeded ${Number(limitSeconds.toPrecision(6))} s`], true, true]),
      limitSeconds * 1000,
    );
  });
  try {
    return await Promise.race([call(), timeoutPromise]);
  } finally {
    if (timer !== undefined) clearTimeout(timer);
  }
}
