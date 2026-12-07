import pandas as pd
import re
from typing import Any


def validate_email_format(df: pd.DataFrame, column: str = "email") -> dict[str, Any]:
    """Validate email addresses in a column using regex."""
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    invalid_emails = []

    for idx, email in df[column].items():
        if pd.isna(email) or email == "":
            invalid_emails.append({"row": int(idx), "value": None, "reason": "missing"})
        elif not re.match(email_pattern, str(email)):
            invalid_emails.append({"row": int(idx), "value": str(email), "reason": "invalid_format"})

    invalid_count = len(invalid_emails)
    status = "passed" if invalid_count == 0 else "failed"

    return {
        "validator": "email_validator",
        "status": status,
        "total_count": invalid_count,
        "details": {
            "invalid_emails": invalid_emails
        }
    }
