from ._meta import Quality, QualityKind

fast = Quality(
    summary="Checks stay fast",
    kind=QualityKind.PERF,
    target="Under one second",
)
