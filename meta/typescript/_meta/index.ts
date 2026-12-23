/** Knowledge objects and the briefing runner (meta-code).
 *
 * Copied from the cclover-project-standards skill into a project's `knowledge/` folder and never edited there; a change
 * is made in the skill with a fixture and copied by `meta/update`. Node 22.6+ / 24+ built-ins only, erasable TypeScript
 * syntax only, zero `@types/node` or external package dependencies.
 */

export { evaluate } from "./checks/evaluate.ts";
export { importError, load, main } from "./cli.ts";
export { Element } from "./core/element.ts";
export { Case, Point, Principle, Question, Rejected, Step } from "./core/elements.ts";
export { Code, Command, Measure, Oversize, Unknown } from "./core/values.ts";
export { field, type FieldSpec, type SchemaRecord } from "./core/fields.ts";
export { globMatch, isDir, isFile, pathExists, projectFiles, readText, relativePath } from "./core/files.ts";
export {
  APPLIES_TO,
  COMPOSITION,
  LIMIT,
  RESTS_ON,
  SATISFY,
  TRACE,
  USE,
  VERIFY,
  CodeObject,
  Kind,
  KnowledgeObject,
  type OneOrMany,
  type Ref,
  Relation,
  many,
  objects,
  resolve,
  sentenceProblem,
} from "./core/model.ts";
export { ROOT, Project, type ProjectInit, activate, currentGraph } from "./core/runtime.ts";
export { Graph } from "./graph.ts";
export { EveryFileIsDocument, EveryPathHasPart, EveryTestIsReferenced } from "./rules/coverage.ts";
export { DirectoryFileLimit, FileLineLimit } from "./rules/limits.ts";
export {
  Actor,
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
export { first_layer, health } from "./views/briefing.ts";
export { describe_types, show } from "./views/inspect.ts";
