"""References still written by hand, registered until each becomes a guide (`architecture.debts.hand_written_references`)."""

from .._meta import Document

briefing = Document(summary="Knowledge objects and the briefing", path="references/briefing.md", when="Before writing or changing a knowledge object or a project's briefing.")
coding = Document(summary="Design-first coding", path="references/coding.md", when="Before designing, writing, or changing code.")
defects = Document(summary="Defects", path="references/defects.md", when="When behaviour differs from what is expected.")
environment = Document(summary="Environment knowledge", path="references/environment.md", when="Before any statement about the machine or deployment.")
irreversible = Document(summary="Irreversible operations", path="references/irreversible.md", when="Before an operation that cannot be undone.")
knowledge_system = Document(summary="The knowledge system", path="references/knowledge-system.md", when="When placing knowledge or tidying documents.")
refactoring = Document(summary="Refactoring", path="references/refactoring.md", when="When the user instructs a repair, a refactor, or a hunt for problems.")
reporting = Document(summary="Reporting", path="references/reporting.md", when="Before each report to the user.")
verification = Document(summary="Verification", path="references/verification.md", when="Before running any check or changing a test.")
meta_design = Document(summary="The meta-code's design", path="meta/README.md", when="Before changing the meta-code or its fixtures.")
