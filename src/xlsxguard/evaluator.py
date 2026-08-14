from dataclasses import dataclass

from .diff_engine import Change


@dataclass(frozen=True)
class Evaluation:
    passed: bool
    allowed_changes: int
    unexpected_changes: int


def evaluate(changes: list[Change]) -> Evaluation:
    allowed = sum(1 for change in changes if change.allowed)
    unexpected = len(changes) - allowed
    return Evaluation(unexpected == 0, allowed, unexpected)
