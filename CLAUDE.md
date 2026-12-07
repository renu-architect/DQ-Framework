# Python Data Quality Agent

## Project Purpose

This project implements a lightweight data quality validation agent that:
- Reads CSV files and analyzes data quality across multiple dimensions
- Detects missing values, duplicate records, and invalid email addresses
- Generates structured quality reports to inform data cleaning decisions

**Learning Goals:** This project demonstrates Claude Code workflows, modular Python design, data validation patterns, and report generation.

---

## Coding Standards

### Python Style
- Follow **PEP 8** for formatting (4-space indentation, snake_case for functions/variables)
- Use type hints where helpful (no rigid requirement, but encouraged for function signatures)
- Keep functions focused and under 50 lines when practical
- Use descriptive names: `validate_email_format()` not `check_email()`

### Module Organization
- Each validator should be **self-contained** and **testable independently**
- Validators return a consistent data structure (dict or dataclass) with:
  - `status` (passed/failed)
  - `count` (number of issues found)
  - `details` (list of affected rows/fields)
- No print statements in validator modules; return data for the report generator to format

### Imports
- Group imports: stdlib → third-party → local (PEP 8 style)
- Avoid circular imports
- Use relative imports within the validators package (e.g., `from . import config`)

---

## Python Version Assumptions

- **Minimum:** Python 3.9
- **Recommended:** Python 3.11+
- Use only standard library + `pandas` (see Dependencies section)
- No f-strings earlier than 3.6; this project assumes 3.9+ so f-strings are standard

---

## Testing Expectations

### Manual Testing
- Test with `sample_data.csv` before considering a feature complete
- Verify each validator works on data with various edge cases:
  - Empty CSV (header only)
  - All rows identical (duplicate test)
  - All fields missing (missing value test)
  - Mixed valid/invalid emails

### Unit Tests (Future)
- If the project grows, add `pytest` tests in `tests/` directory
- Each validator should have a test file matching its module name

### No Rigid Test Framework Required Yet
- For now, manual testing with sample data is sufficient
- Claire will flag if comprehensive tests become necessary

---

## Rules for Modifying Files

### Before Making Significant Changes
**Always explain your plan first** before editing or creating files:
1. Describe what you understand about the current state
2. Propose the changes and why
3. Wait for approval before implementing

**Significant changes include:**
- Adding new modules or validators
- Refactoring core logic
- Changing the report format or output
- Adding new dependencies

### Minimal Changes Don't Require Approval
- Small bug fixes (with brief inline explanation in the commit/message)
- Fixing typos or improving comments
- Adjusting whitespace or formatting

### Avoid Unnecessary Dependencies
**Constraint:** Keep the project lightweight
- Only add external packages if they solve a problem that stdlib cannot
- Current approved packages: `pandas` (for CSV handling)
- Before adding any new dependency, explain:
  - Why the stdlib alternative doesn't work
  - What value it adds
  - Cost/benefit trade-off

**Instead of adding packages:**
- Use `csv` module if pandas feels too heavy for a specific task
- Use `re` for email validation (no email-validator library)
- Use `json` for structured reports (no fancy serialization libs)

---

## Project Structure

```
C:\Renu\ClaudeLearning/
├── CLAUDE.md                 # This file
├── main.py                   # Entry point
├── data_loader.py           # CSV reading
├── validators/
│   ├── __init__.py
│   ├── missing_values.py    # Detect nulls/empty values
│   ├── duplicates.py        # Identify duplicate rows
│   └── email_validator.py   # Validate email addresses
├── report_generator.py      # Format and output quality report
├── requirements.txt         # Dependencies (pandas only)
└── sample_data.csv          # Test data with intentional issues
```

---

## Workflow for Adding Features

1. **Propose** (explain plan, get approval)
2. **Implement** (write code following standards above)
3. **Test manually** (run against sample_data.csv)
4. **Commit** (clear message describing what changed and why)

---

## Questions & Decisions

### Report Format
- [ ] Text-based (console output)?
- [ ] JSON (machine-readable)?
- [ ] HTML (formatted/visual)?
- [ ] Multiple formats?

**Status:** Pending user feedback

---

## Contact & Learning Context

This project is part of learning **Claude Code** and **CCAR-F** workflows. Questions or clarifications should be discussed before implementation.
