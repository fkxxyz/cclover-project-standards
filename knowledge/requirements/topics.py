"""The requirements grouped by the concern a change touches, so a session reads what binds it before knowing any file."""

from .._meta import Topic
from ..architecture import constraints
from . import product
from .features import engineering, governance, knowledge_system

briefing = Topic(
    summary="What a session reads first and the objects it prints, read when a change touches the briefing, its views or the knowledge objects.",
    holds=(
        knowledge_system.briefing,
        knowledge_system.objects,
        product.briefing_read_whole,
        product.fast_briefing,
    ),
)
guidance = Topic(
    summary="How a task is worked and checked, read when a change touches a guide, a check, a repair or how work is verified.",
    holds=(
        engineering.coding,
        engineering.verification,
        engineering.repair,
        engineering.defects,
        engineering.operations,
        product.fast_gate,
    ),
)
governance = Topic(
    summary="How a project stays under control through the skill, its owner and its upkeep, read when a change touches the skill, its standards, its reports or its knowledge rules.",
    holds=(
        governance.loading,
        governance.ownership,
        governance.upkeep,
        governance.reports,
        product.maintainable,
    ),
)
meta = Topic(
    summary="What every project copies and where the skill lives, read when a change touches the meta-code, its copy in a project or the skill's installation.",
    holds=(constraints.installed_by_name, constraints.standard_library_only),
)
