import pandas as pd
from typing import Any


def validate_duplicates(df: pd.DataFrame) -> dict[str, Any]:
    """Identify exact duplicate rows."""
    duplicated_mask = df.duplicated(keep=False)
    duplicate_rows = df[duplicated_mask].index.tolist()
    duplicate_count = len(duplicate_rows)

    status = "passed" if duplicate_count == 0 else "failed"

    return {
        "validator": "duplicates",
        "status": status,
        "total_count": duplicate_count,
        "details": {
            "duplicate_row_indices": duplicate_rows
        }
    }
