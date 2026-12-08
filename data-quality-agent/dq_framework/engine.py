import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import reduce
from typing import Any, Optional

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from .config_loader import DQConfig
from .gate import evaluate_gate
from .rules import apply_rule

OVERALL_RULE = "__overall__"
METRICS_SCHEMA = (
    "run_id string, table_name string, layer string, rule_name string, "
    "rule_type string, severity string, failed_count long, total_count long, "
    "checked_at timestamp"
)
METRICS_COLUMNS = [
    "run_id", "table_name", "layer", "rule_name", "rule_type",
    "severity", "failed_count", "total_count", "checked_at",
]


@dataclass
class DQResult:
    valid_df: DataFrame
    invalid_df: DataFrame
    metrics: list[dict[str, Any]]
    total_rows: int
    invalid_rows: int
    gate_status: str
    run_id: str


def run_checks(df: DataFrame, config: DQConfig, run_id: Optional[str] = None) -> DQResult:
    """Split df into valid and quarantined rows and compute per-rule metrics.

    Rules with severity "warn" are counted in metrics but never quarantine a row.
    """
    run_id = run_id or uuid.uuid4().hex
    checked_at = datetime.now(timezone.utc)

    flagged = df
    flag_cols = []
    for i, rule in enumerate(config.rules):
        flag_col = f"__dq_fail_{i}"
        flagged = apply_rule(flagged, rule, flag_col)
        flag_cols.append(flag_col)

    error_flags = [F.col(c) for c, r in zip(flag_cols, config.rules) if r.severity == "error"]
    is_invalid = reduce(lambda a, b: a | b, error_flags) if error_flags else F.lit(False)

    counts = flagged.agg(
        F.count(F.lit(1)).alias("__total"),
        F.sum(is_invalid.cast("int")).alias("__invalid"),
        *[F.sum(F.col(c).cast("int")).alias(c) for c in flag_cols],
    ).first()

    total_rows = counts["__total"] or 0
    invalid_rows = counts["__invalid"] or 0

    failed_rules = F.filter(
        F.array(*[F.when(F.col(c), F.lit(r.name)) for c, r in zip(flag_cols, config.rules)]),
        lambda x: x.isNotNull(),
    )
    valid_df = flagged.filter(~is_invalid).drop(*flag_cols)
    invalid_df = (
        flagged.filter(is_invalid)
        .withColumn("_dq_failed_rules", failed_rules)
        .withColumn("_dq_run_id", F.lit(run_id))
        .withColumn("_dq_checked_at", F.current_timestamp())
        .drop(*flag_cols)
    )

    def metric(rule_name: str, rule_type: str, severity: str, failed: int) -> dict[str, Any]:
        return {
            "run_id": run_id, "table_name": config.table, "layer": config.layer,
            "rule_name": rule_name, "rule_type": rule_type, "severity": severity,
            "failed_count": int(failed or 0), "total_count": int(total_rows),
            "checked_at": checked_at,
        }

    metrics = [metric(r.name, r.type, r.severity, counts[c])
               for c, r in zip(flag_cols, config.rules)]
    metrics.append(metric(OVERALL_RULE, "overall", "error", invalid_rows))

    return DQResult(
        valid_df=valid_df,
        invalid_df=invalid_df,
        metrics=metrics,
        total_rows=int(total_rows),
        invalid_rows=int(invalid_rows),
        gate_status=evaluate_gate(total_rows, invalid_rows, config.gate),
        run_id=run_id,
    )
