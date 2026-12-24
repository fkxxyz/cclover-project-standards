/** What the project as a whole lacks or exceeds: documents, the reading rule, chapters, pillars and budgets. */

import { globMatch, isFile, projectFiles, readText } from "../core/files.ts";
import { KnowledgeObject, estimateTokens, resolve } from "../core/model.ts";
import { Project } from "../core/runtime.ts";
import { cmpStr } from "../core/text.ts";
import { Graph } from "../graph.ts";
import { DOCUMENT_GLOB, unguardedDocuments, unguardedPaths, unusedCode } from "../rules/coverage.ts";
import { Module } from "../schema/architecture.ts";
import { BRIEFING_RULE, Document } from "../schema/documents.ts";
import { GOVERNANCE_KIND_LIST } from "../schema/governance.ts";
import { whereFor } from "../views/areas.ts";

/** What the project as a whole still lacks or exceeds. */
export function completeness(graph: Graph, project: Project, size: number): Array<[string, string]> {
  return [
    ...unregisteredDocuments(),
    ...unownedPaths(),
    ...readingRule(),
    ...emptyEntries(graph),
    ...unusedFiles(),
    ...emptyChapters(graph),
    ...emptyPillars(graph),
    ...overFirstLayer(project, size),
  ];
}

function unregisteredDocuments(): Array<[string, string]> {
  const loose = unguardedDocuments();
  if (!loose.length) return [];
  const noun = loose.length === 1 ? "file matches" : "files match";
  return [
    [
      "structure",
      `${loose.length} ${noun} ${DOCUMENT_GLOB} and no Document or Generated names them, first: ${loose.slice(0, 3).join(", ")}`,
    ],
  ];
}

function unownedPaths(): Array<[string, string]> {
  return unguardedPaths().map((top) => ["structure", `no module owns ${top}`]);
}

function emptyEntries(graph: Graph): Array<[string, string]> {
  return graph.modules.flatMap((m) =>
    m.entries
      .filter((g) => !projectFiles().some((p) => globMatch(p, g)))
      .map((g): [string, string] => [graph.nameOf.get(m)!, `\`entries\` glob matches no file: ${g}`]),
  );
}

function unusedFiles(): Array<[string, string]> {
  return unusedCode().map((path) => [
    path,
    "nothing uses it: delete it, or declare what loads it with a Command, a test reference or `Module.entries`",
  ]);
}

function readingRule(): Array<[string, string]> {
  if (!isFile("AGENTS.md") || readText("AGENTS.md").split(/\s+/).filter(Boolean).join(" ").includes(BRIEFING_RULE)) {
    return [];
  }
  return [
    [
      "structure",
      `AGENTS.md lacks the reading rule for the briefing command: import \`BRIEFING_RULE\` from the meta-code and render it beside the command (${BRIEFING_RULE})`,
    ],
  ];
}

function emptyChapters(graph: Graph): Array<[string, string]> {
  const answered = new Set<number>();
  for (const o of graph.objs) {
    // what the meta-code carries is every project's alike, so it answers no chapter for one of them
    for (const c of o.isCarried() ? [] : (o.constructor as typeof KnowledgeObject).chapter) answered.add(c);
    if (o instanceof Document) {
      for (const c of o.unmigrated) answered.add(c);
    }
  }
  const found: Array<[string, string]> = [];
  for (let n = 1; n <= 12; n++) {
    if (!answered.has(n)) found.push(["structure", `arc42 chapter ${n} has no object`]);
  }
  return found;
}

function emptyPillars(graph: Graph): Array<[string, string]> {
  const covered = new Set(graph.objs.map((o) => o.governanceKind()));
  return GOVERNANCE_KIND_LIST.filter((k) => !covered.has(k)).map((k) => ["structure", `governance kind ${k.value} has no object`]);
}

function overFirstLayer(project: Project, size: number): Array<[string, string]> {
  if (size <= project.budget) return [];
  return [["structure", `first layer is ${size} tokens, over the budget of ${project.budget}`]];
}

/** Modules whose `where` prints more than the project's budget. */
export function whereBudgetWarnings(graph: Graph, project: Project): Array<[string, string]> {
  if (project.where_budget === null) return [];
  const parents = new Set<unknown>();
  for (const m of graph.objs) {
    if (m instanceof Module && m.parent !== null) parents.add(resolve(m.parent));
  }
  const over: Array<[number, string]> = [];
  for (const m of graph.objs) {
    if (m instanceof Module && !parents.has(m)) {
      const [printed] = whereFor(graph, m);
      const tokens = estimateTokens(printed);
      if (tokens > project.where_budget) over.push([tokens, graph.nameOf.get(m)!]);
    }
  }
  if (!over.length) return [];
  over.sort((a, b) => b[0] - a[0] || cmpStr(a[1], b[1]));
  const [worstTokens, worstName] = over[0]!;
  const noun = over.length === 1 ? "module" : "modules";
  return [
    [
      "structure",
      `${over.length} ${noun} over the where budget of ${project.where_budget.toLocaleString("en-US")}, worst: ${worstName} (${worstTokens.toLocaleString("en-US")})`,
    ],
  ];
}
