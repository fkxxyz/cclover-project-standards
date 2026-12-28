from ._meta import Topic
from . import requirements
from .architecture import goals
from .limits import a, b, c, d, e, f

shopping = Topic(
    summary="What a shopper buys and pays for, read when a change touches carts, prices or checkout.",
    holds=(
        goals.one_currency,
        requirements.fast,
        requirements.buying,
        requirements.paying,
        a.rule_00, a.rule_01, a.rule_02, a.rule_03, a.rule_04,
        b.rule_05, b.rule_06, b.rule_07, b.rule_08, b.rule_09,
    ),
)
quality_mid = Topic(
    summary="The measured response budgets of the catalogue and checkout, read when a change touches what a page loads.",
    holds=(
        requirements.tidy,
        c.rule_10, c.rule_11, c.rule_12, c.rule_13, c.rule_14,
        d.rule_15, d.rule_16, d.rule_17, d.rule_18, d.rule_19,
    ),
)
quality_late = Topic(
    summary="The remaining response budgets of the shop, read when a change touches shared caches or cart totals.",
    holds=(
        e.rule_20, e.rule_21, e.rule_22, e.rule_23, e.rule_24,
        f.rule_25, f.rule_26, f.rule_27, f.rule_28, f.rule_29,
    ),
)
checks = Topic(
    summary="The checks a paid cart must pass, read when a change touches payment verification.",
    holds=(requirements.checkout, requirements.emptied),
)

shared = Topic(
    summary="The first concern named shared, read when checking that colliding short names stay distinct.",
    holds=(requirements.fast,),
)
