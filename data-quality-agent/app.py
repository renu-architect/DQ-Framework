import streamlit as st
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
from quality_service import run_quality_check


st.set_page_config(page_title="Data Quality Agent", layout="wide")
st.title("📊 Data Quality Agent")

st.markdown("---")

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Upload CSV File")
    uploaded_file = st.file_uploader("Choose a CSV file", type="csv")

with col2:
    st.write("")
    st.write("")
    preview_btn = st.button("👁️ Preview Data", use_container_width=True)

st.markdown("---")

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

    if preview_btn:
        st.subheader("Data Preview")
        st.dataframe(df.head(10), use_container_width=True)
        st.caption(f"Showing first 10 of {len(df)} rows")

    st.markdown("---")

    col_check = st.columns(1)[0]
    with col_check:
        check_btn = st.button("✅ Run Data Quality Check", type="primary", use_container_width=True)

    if check_btn:
        st.markdown("---")

        with st.spinner("Running data quality checks..."):
            results = run_quality_check(df)

        if results["status"] == "success":
            st.success("Quality check completed!")

            st.markdown("### 📈 Data Overview")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Rows", results["data_shape"]["rows"])
            with col2:
                st.metric("Total Columns", results["data_shape"]["columns"])
            with col3:
                st.metric("Total Issues", results["summary"]["total_issues"])
            with col4:
                status = results["summary"]["overall_status"].upper()
                status_color = "🟢" if status == "PASSED" else "🔴"
                st.metric("Overall Status", status_color + " " + status)

            st.markdown("---")
            st.markdown("### 🔍 Detailed Results")

            for validator in results["validators"]:
                validator_name = validator.get("validator", "Unknown")
                status = validator.get("status", "unknown")
                issue_count = validator.get("total_count", 0)
                details = validator.get("details", {})

                status_emoji = "✅" if status == "passed" else "❌"

                with st.expander(f"{status_emoji} {validator_name.replace('_', ' ').title()} ({issue_count} issues)"):
                    if validator_name == "missing_values":
                        st.write("**Missing Values by Column:**")
                        for column, col_data in details.items():
                            col_count = col_data.get("count", 0)
                            row_indices = col_data.get("rows", [])
                            st.write(f"- **{column}**: {col_count} missing (rows: {row_indices})")

                    elif validator_name == "duplicates":
                        dup_rows = details.get("duplicate_row_indices", [])
                        if dup_rows:
                            st.write(f"**Duplicate rows found at indices:** {dup_rows}")
                        else:
                            st.write("✅ No duplicate rows detected")

                    elif validator_name == "email_validator":
                        invalid_emails = details.get("invalid_emails", [])
                        if invalid_emails:
                            email_df = pd.DataFrame(invalid_emails)
                            st.dataframe(email_df, use_container_width=True)
                        else:
                            st.write("✅ All emails are valid")

            st.markdown("---")
            st.markdown("### 📋 Summary")
            summary = results["summary"]
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Validators Passed", summary["validators_passed"])
            with col2:
                st.metric("Validators Failed", summary["validators_failed"])
            with col3:
                st.metric("Total Issues Found", summary["total_issues"])

        else:
            st.error(f"Error during quality check: {results.get('error', 'Unknown error')}")

else:
    st.info("👆 Upload a CSV file to get started")
