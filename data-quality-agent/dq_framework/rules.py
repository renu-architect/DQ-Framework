from pyspark.sql import Column, DataFrame, Window
from pyspark.sql import functions as F

from .config_loader import Rule


def apply_rule(df: DataFrame, rule: Rule, flag_col: str) -> DataFrame:
    """Add a non-null boolean column that is True when the row fails the rule."""
    if rule.type == "unique":
        window = Window.partitionBy(*rule.columns).orderBy(F.monotonically_increasing_id())
        return df.withColumn(flag_col, F.row_number().over(window) > 1)
    return df.withColumn(flag_col, F.coalesce(_failure_condition(rule), F.lit(False)))


def _failure_condition(rule: Rule) -> Column:
    value = F.col(rule.column)
    text = value.cast("string")
    present = value.isNotNull() & (F.trim(text) != "")

    if rule.type == "not_null":
        return ~present
    if rule.type == "regex":
        return present & ~text.rlike(rule.pattern)
    if rule.type == "range":
        number = value.cast("double")
        failed = number.isNull()
        if rule.min_value is not None:
            failed = failed | (number < rule.min_value)
        if rule.max_value is not None:
            failed = failed | (number > rule.max_value)
        return present & failed
    if rule.type == "allowed_values":
        return present & ~text.isin(list(rule.values))
    raise ValueError(f"Unsupported rule type: {rule.type}")
