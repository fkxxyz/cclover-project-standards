"""References still written by hand, registered until each becomes a guide (`architecture.debts.hand_written_references`)."""

from .._meta import Document

briefing = Document(summary="Knowledge objects and the briefing", path="references/briefing.md", when="Before writing or changing a knowledge object (a module, decision, requirement, debt…) or a project's briefing, and when a briefing fails, misleads, or exceeds its budget.")
coding = Document(summary="Design-first coding", path="references/coding.md", when="Before designing, writing, or changing code, since design comes first.")
defects = Document(summary="Defects", path="references/defects.md", when="When behaviour differs from what is expected (a bug report, a failing test, any error), before investigating or fixing.")
environment = Document(summary="Environment knowledge", path="references/environment.md", when="Before any statement about the machine or deployment (a host, path, address, domain, or what is installed, stored or running there), a script that needs one, or a machine's identity in a repository.")
irreversible = Document(summary="Irreversible operations", path="references/irreversible.md", when="Before an operation that cannot be undone: rewriting history, force-pushing, deleting or migrating data, changing a production system.")
knowledge_system = Document(summary="The knowledge system", path="references/knowledge-system.md", when="When writing or editing documents, deciding where knowledge belongs, tidying documents, or setting up or migrating a project's knowledge system.")
refactoring = Document(summary="Refactoring", path="references/refactoring.md", when="When the user instructs a repair, a refactor, or a hunt for problems, or a task stopped because its area is out of control and the user chose to repair it first.")
verification = Document(summary="Verification", path="references/verification.md", when="Before running any check, adding or removing a test, or when told to tidy the tests.")
meta_design = Document(summary="The meta-code's design", path="meta/README.md", when="Before changing the meta-code or its fixtures.")
