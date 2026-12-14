"""References still written by hand, registered until each becomes a guide."""

from .._meta import Document
from ..requirements import users

briefing = Document(summary="Knowledge objects and the briefing", path="references/briefing.md", when=(users.knowledge_change, users.out_of_control))
coding = Document(summary="Design-first coding", path="references/coding.md", when=users.code_change)
defects = Document(summary="Defects", path="references/defects.md", when=users.defect)
environment = Document(summary="Environment knowledge", path="references/environment.md", when=users.machine_fact)
irreversible = Document(summary="Irreversible operations", path="references/irreversible.md", when="Before an operation that cannot be undone: rewriting history, force-pushing, deleting or migrating data, changing a production system.")
knowledge_system = Document(summary="The knowledge system", path="references/knowledge-system.md", when=(users.knowledge_change, users.learned, users.migration))
refactoring = Document(summary="Refactoring", path="references/refactoring.md", when=users.out_of_control)
verification = Document(summary="Verification", path="references/verification.md", when=users.checking)
