from .config_loader import GateConfig

PASSED = "passed"
QUARANTINED = "quarantined"
BREACHED = "breached"


class DataQualityGateError(RuntimeError):
    pass


def evaluate_gate(total_rows: int, invalid_rows: int, gate: GateConfig) -> str:
    if invalid_rows == 0:
        return PASSED
    failure_rate = invalid_rows / total_rows if total_rows else 0.0
    return BREACHED if failure_rate > gate.max_failure_rate else QUARANTINED
