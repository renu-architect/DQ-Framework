import pandas as pd
from typing import Any


def validate_missing_values(df: pd.DataFrame) -> dict[str, Any]:
    """Check for missing values (NaN, None, empty strings) per column."""
    missing_by_column = {}
    total_missing = 0

    for column in df.columns:
        null_count = df[column].isna().sum()
        empty_count = (df[column] == "").sum() if df[column].dtype == "object" else 0
        column_missing = null_count + empty_count

        if column_missing > 0:
            missing_by_column[column] = {
                "count": column_missing,
                "rows": df[df[column].isna() | (df[column] == "")].index.tolist()
            }
            total_missing += column_missing

    status = "passed" if total_missing == 0 else "failed"

    return {
        "validator": "missing_values",
        "status": status,
        "total_count": total_missing,
        "details": missing_by_column
    }
