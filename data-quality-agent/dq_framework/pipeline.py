from typing import Callable, Optional

from pyspark.sql import DataFrame

from .config_loader import DQConfig
from .engine import METRICS_COLUMNS, METRICS_SCHEMA, DQResult, run_checks
from .gate import BREACHED, DataQualityGateError


def process_batch(
    df: DataFrame,
    config: DQConfig,
    target_table: str,
    quarantine_table: str,
    metrics_table: str,
    run_id: Optional[str] = None,
) -> Optional[DQResult]:
    """Validate df, quarantine bad rows, record metrics, and load valid rows.

    Quarantine rows and metrics are always written. Valid rows are written to
    target_table unless the gate is breached and abort_on_breach is set.
    """
    if len(df.head(1)) == 0:
        return None

    result = run_checks(df, config, run_id)
    spark = df.sparkSession

    if result.invalid_rows:
        result.invalid_df.write.format("delta").mode("append").saveAsTable(quarantine_table)

    metric_rows = [tuple(m[c] for c in METRICS_COLUMNS) for m in result.metrics]
    spark.createDataFrame(metric_rows, METRICS_SCHEMA) \
        .write.format("delta").mode("append").saveAsTable(metrics_table)

    if result.gate_status == BREACHED and config.gate.abort_on_breach:
        raise DataQualityGateError(
            f"{config.table}: {result.invalid_rows}/{result.total_rows} rows failed "
            f"(limit {config.gate.max_failure_rate:.0%}); nothing written to {target_table}"
        )

    result.valid_df.write.format("delta").mode("append").saveAsTable(target_table)
    return result


def make_foreach_batch(
    config: DQConfig,
    target_table: str,
    quarantine_table: str,
    metrics_table: str,
) -> Callable[[DataFrame, int], None]:
    """Return a function for writeStream.foreachBatch(...)."""
    def handler(batch_df: DataFrame, batch_id: int) -> None:
        process_batch(
            batch_df, config, target_table, quarantine_table, metrics_table,
            run_id=f"{config.table}-batch-{batch_id}",
        )
    return handler
