/** What the project as a whole lacks or exceeds: documents, the reading rule, chapters and pillars. */

import { globMatch, isFile, projectFiles, readText } from "../core/files.ts";
import { KnowledgeObject } from "../core/model.ts";
import { Graph } from "../graph.ts";
import {
  DOCUMENT_GLOB,
  unguardedDocuments,
  unguardedLargeModules,
  unguardedPaths,
  unusedCode,
} from "../rules/coverage.ts";
import { BRIEFING_RULE, moduleSources, sectionsOf } from "../schema/documents.ts";
import { GOVERNANCE_KIND_LIST } from "../schema/governance.ts";

/** What the project as a whole still lacks or exceeds. */
export function completeness(graph: Graph): Array<[string, string]> {
  return [
    ...unregisteredDocuments(),
    ...unownedPaths(),
    ...readingRule(),
    ...emptyEntries(graph),
    ...unusedFiles(),
    ...largeModules(),
    ...emptyModuleGuides(graph),
    ...emptyChapters(graph),
    ...emptyPillars(graph),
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

function largeModules(): Array<[string, string]> {
  return unguardedLargeModules();
}

function emptyModuleGuides(graph: Graph): Array<[string, string]> {
  return graph.modules
    .filter((m) => sectionsOf(m).length > 0 && moduleSources(m).length === 0)
    .map((m): [string, string] => [
      graph.nameOf.get(m)!,
      "module guide cites no code: add a `Source` pointing to a file or directory this module owns",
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
