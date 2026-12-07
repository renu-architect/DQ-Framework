import json
from pathlib import Path
from typing import Any


class NumpyEncoder(json.JSONEncoder):
    """Handle numpy/pandas types in JSON serialization."""
    def default(self, obj):
        if hasattr(obj, 'item'):
            return obj.item()
        return super().default(obj)

    def encode(self, o):
        result = super().encode(o)
        return result.replace('NaN', 'null')


def generate_report(results: list[dict[str, Any]], output_path: str) -> dict[str, Any]:
    """Aggregate validator results and save as JSON report."""
    report = {
        "data_quality_report": {
            "validators": results,
            "summary": _calculate_summary(results)
        }
    }

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2, cls=NumpyEncoder)

    return report


def _calculate_summary(results: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate overall quality metrics."""
    total_issues = sum(r.get("total_count", 0) for r in results)
    passed_validators = sum(1 for r in results if r.get("status") == "passed")
    total_validators = len(results)

    return {
        "total_issues_found": total_issues,
        "validators_passed": passed_validators,
        "validators_total": total_validators,
        "overall_status": "passed" if passed_validators == total_validators else "failed"
    }
