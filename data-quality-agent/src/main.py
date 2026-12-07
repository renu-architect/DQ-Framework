import sys
from pathlib import Path

from data_loader import load_csv
from validators.missing_values import validate_missing_values
from validators.duplicates import validate_duplicates
from validators.email_validator import validate_email_format
from report_generator import generate_report


def main():
    """Orchestrate data quality validation workflow."""
    data_dir = Path(__file__).parent.parent / "data"
    csv_file = data_dir / "customers.csv"
    report_output = Path(__file__).parent.parent / "reports" / "data_quality_report.json"

    try:
        df = load_csv(str(csv_file))
        print(f"✓ Loaded {len(df)} records from {csv_file.name}")

        results = [
            validate_missing_values(df),
            validate_duplicates(df),
            validate_email_format(df)
        ]

        report = generate_report(results, str(report_output))

        summary = report["data_quality_report"]["summary"]
        print(f"\n📊 Data Quality Report Summary:")
        print(f"  Total Issues Found: {summary['total_issues_found']}")
        print(f"  Validators Passed: {summary['validators_passed']}/{summary['validators_total']}")
        print(f"  Overall Status: {summary['overall_status'].upper()}")
        print(f"\n✓ Report saved to {report_output}")

        return 0

    except FileNotFoundError as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"❌ Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
