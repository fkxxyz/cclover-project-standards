/** Knowledge objects and the briefing runner (meta-code).
 *
 * Copied from the cclover-project-standards skill into a project's `knowledge/` folder and never edited there; a change
 * is made in the skill with a fixture and copied by `meta/update`. Node 22.6+ / 24+ built-ins only, erasable TypeScript
 * syntax only, zero `@types/node` or external package dependencies.
 */

export { evaluate } from "./checks/evaluate.ts";
import { reportImportErrors } from "./cli.ts";

reportImportErrors();

export { importError, load, main } from "./cli.ts";
export { Case, Code, Measure, Point, Principle, Question, Rejected, Step } from "./core/elements.ts";
export { field, type FieldSpec, type SchemaRecord } from "./core/fields.ts";
export { globMatch, isDir, isFile, pathExists, projectFiles, readText, relativePath } from "./core/files.ts";
export {
  APPLIES_TO,
  COMPOSITION,
  LIMIT,
  REFINE,
  RESTS_ON,
  SATISFY,
  TRACE,
  USE,
  VERIFY,
  CodeObject,
  KnowledgeObject,
  type OneOrMany,
  type Ref,
  Relation,
  many,
  objects,
  resolve,
  sentenceProblem,
  testsOf,
} from "./core/model.ts";
export { ROOT, Project, type ProjectInit, currentGraph } from "./core/runtime.ts";
export { Graph } from "./graph.ts";
export * as control from "./schema/control.ts";
export { EveryFileIsDocument, EveryFileIsUsed, EveryPathHasPart, EveryTestIsReferenced } from "./rules/coverage.ts";
export { DirectoryFileLimit, FileLineLimit } from "./rules/limits.ts";
export { Oversize } from "./rules/whitelist.ts";
export {
  Actor,
  Command,
  Concept,
  Constraint,
  Debt,
  Decision,
  Evidence,
  Module,
  Node,
  type ReasonItem,
  Scenario,
  Strategy,
  Term,
  Topic,
  HelpCommand,
} from "./schema/architecture.ts";
export { BRIEFING_RULE, Anchor, Document, Generated, Guide, Page, Section, guideName } from "./schema/documents.ts";
export { GovernanceKind, Placement, Rule, Standard } from "./schema/governance.ts";
export {
  Agent,
  Circumstance,
  Criterion,
  Fact,
  Feature,
  Goal,
  Need,
  Premise,
  Problem,
  Quality,
  QualityKind,
  Situation,
  Story,
  User,
} from "./schema/requirements.ts";
export { firstLayer, health } from "./views/briefing.ts";
export { show } from "./views/inspect.ts";
