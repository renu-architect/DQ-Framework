import pandas as pd
from typing import Any

from validators.missing_values import validate_missing_values
from validators.duplicates import validate_duplicates
from validators.email_validator import validate_email_format


def run_quality_check(df: pd.DataFrame) -> dict[str, Any]:
    """
    Run all data quality validators on a DataFrame.
    Returns structured results (not JSON file).
    """
    results = {
        "status": "success",
        "data_shape": {
            "rows": len(df),
            "columns": len(df.columns)
        },
        "validators": []
    }

    try:
        results["validators"].append(validate_missing_values(df))
        results["validators"].append(validate_duplicates(df))

        if "email" in df.columns:
            results["validators"].append(validate_email_format(df, "email"))

        results["summary"] = _build_summary(results["validators"])

    except Exception as e:
        results["status"] = "error"
        results["error"] = str(e)

    return results


def _build_summary(validators: list[dict[str, Any]]) -> dict[str, Any]:
    """Build high-level summary from validator results."""
    summary = {
        "total_issues": 0,
        "validators_passed": 0,
        "validators_failed": 0,
        "overall_status": "passed"
    }

    for validator in validators:
        total = validator.get("total_count", 0)
        summary["total_issues"] += total

        if validator.get("status") == "passed":
            summary["validators_passed"] += 1
        else:
            summary["validators_failed"] += 1

    if summary["validators_failed"] > 0:
        summary["overall_status"] = "failed"

    return summary
