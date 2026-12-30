

import streamlit as st
import pandas as pd
import re

st.set_page_config(
    page_title="Data Quality Checker",
    layout="wide"
)
st.markdown("""
<style>

/* Dashboard Background */
.stApp {
    background: #f0fdfa;
    color: #1e293b;
}

/* Main Title */
.stApp h1 {
    background: linear-gradient(110deg, #4338ca, #0d9488);
    color: white !important;
    padding: 25px;
    border-radius: 15px;
    text-align: center;
}

/* Section Headings */
.stApp h2, .stApp h3 {
    color: #4338ca;
    font-weight: 700;
}

/* Upload Box */
[data-testid="stFileUploaderDropzone"] {
    background: #e0f2fe;
    border: 2px dashed #0d9488;
    border-radius: 15px;
}

/* KPI Cards */
[data-testid="stMetric"] {
    background: #ffffff;
    padding: 20px;
    border-radius: 15px;
    border-left: 5px solid #0d9488;
    box-shadow: 0 4px 15px #00000015;
}

[data-testid="stMetricValue"] {
    color: #4338ca;
    font-weight: 800;
}

/* Buttons */
.stButton button,
.stDownloadButton button {
    background: linear-gradient(90deg, #4338ca, #0d9488);
    color: white !important;
    border: none;
    border-radius: 10px;
    font-weight: 700;
}

/* Success Messages */
.stSuccess {
    background: #dcfce7;
    border-left: 5px solid #16a34a;
}

/* Warning Messages */
.stWarning {
    background: #fef3c7;
    border-left: 5px solid #f59e0b;
}

/* Error Messages */
.stError {
    background: #fee2e2;
    border-left: 5px solid #dc2626;
}

/* Data Table */
[data-testid="stDataFrame"] {
    border: 1px solid #99f6e4;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)
st.title("Automated Data Quality Checker")

st.write("Upload your dataset to detect data quality issues.")

uploaded_file = st.file_uploader(
    "Upload CSV or Excel File",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    if uploaded_file.name.lower().endswith(".csv"):
        df = pd.read_csv(uploaded_file, dtype=str)
    else:
        df = pd.read_excel(uploaded_file, dtype=str)

    st.subheader("Dataset Preview")
    st.dataframe(df)

    col1, col2 = st.columns(2)

    col1.metric("Total Rows", len(df))
    col2.metric("Total Columns", len(df.columns))

    errors = []

    st.subheader("Manual Validation Rules")

    manual_column = st.selectbox(
        "Select Column",
        df.columns.tolist()
    )

    manual_rules = st.multiselect(
        "Select Validation Rules",
        [
            "Missing Value Check",
            "Duplicate Value Check",
            "Numeric Validation",
            "Range Validation"
        ]
    )

    
    if "Range Validation" in manual_rules:
        min_value = st.number_input("Minimum Value", value=0.0)
        max_value = st.number_input("Maximum Value", value=100.0)
    def validate_data(df):
        errors = []
    

        for column in df.columns:

            name = column.lower().strip().replace(" ", "_")
            duplicates = df[column].duplicated(keep=False)

            for row, value in df[column].items():

                def add_error(message):
                    errors.append({
                        "Row": row + 1,
                        "Column": column,
                        "Value": value,
                        "Error": message
                    })

                if pd.isna(value) or str(value).strip() == "":
                    add_error("Missing Value")
                    continue

                text = str(value).strip()

                if name in ["serial_id", "id", "employee_id"]:
                    if duplicates.loc[row]:
                        add_error("Duplicate ID")

                elif name in ["name", "city"]:
                    if not any(c.isalpha() for c in text) or any(c.isdigit() for c in text):
                        add_error("Invalid Text")

                elif name == "age":

                    number = pd.to_numeric(text, errors="coerce")

                    if pd.isna(number):
                        add_error("Invalid Data Type")

                    elif not 0 <= number <= 120:
                        add_error("Invalid Age Range")

                elif name in ["phone", "phone_number", "mobile"]:
                    if not re.fullmatch(r"[0-9]{10}", text):
                        add_error("Invalid Phone Number")

                elif name in ["email", "email_id"]:
                    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", text):
                        add_error("Invalid Email Format")

                # Manual Validation Engine
        manual_duplicates = df[manual_column].duplicated(keep=False)

        for row, value in df[manual_column].items():

            def add_manual_error(message):
                errors.append({
                    "Row": row + 1,
                    "Column": manual_column,
                    "Value": value,
                    "Error": message
                })

            if pd.isna(value) or str(value).strip() == "":
                if "Missing Value Check" in manual_rules:
                    add_manual_error("Manual: Missing Value")
                continue

            if "Duplicate Value Check" in manual_rules:
                if manual_duplicates.loc[row]:
                    add_manual_error("Manual: Duplicate Value")

            numeric_value = pd.to_numeric(value, errors="coerce")

            if "Numeric Validation" in manual_rules:
                if pd.isna(numeric_value):
                    add_manual_error("Manual: Invalid Numeric Value")

            if "Range Validation" in manual_rules:
                if pd.isna(numeric_value):
                    add_manual_error("Manual: Invalid Range Value")
                elif not min_value <= numeric_value <= max_value:
                    add_manual_error("Manual: Value Out of Range")
        error_report = pd.DataFrame(

            errors,
            columns=["Row", "Column", "Value", "Error"]
        )

        return error_report

    if st.button("Check Data Quality"):
        error_report = validate_data(df)
        st.subheader("Data Quality Report")

        st.metric("Total Errors", len(error_report))

        if error_report.empty:
            st.success("No errors detected!")
        else:
            st.dataframe(error_report)

            st.download_button(
                label="Download Error Report",
                data=error_report.to_csv(index=False),
                file_name="error_report.csv",
                mime="text/csv"
            )
            


if uploaded_file is not None:

    st.divider()
    st.header("Data Cleaning Engine")

    file_key = (uploaded_file.name, uploaded_file.getvalue())

    if st.session_state.get("cleaning_file_key") != file_key:
        st.session_state["cleaning_file_key"] = file_key
        st.session_state["cleaned_df"] = df.copy()

    cleaned_df = st.session_state["cleaned_df"].copy()

    remove_spaces = st.checkbox("Remove Extra Spaces")
    remove_duplicates = st.checkbox("Remove Duplicate Rows")
    remove_column_duplicates = st.checkbox("Remove Duplicates by Column")

    if remove_spaces:
        for column in cleaned_df.columns:
            cleaned_df[column] = cleaned_df[column].map(
                lambda value: value.strip()
                if isinstance(value, str) else value
            )

    if remove_duplicates:
        cleaned_df = cleaned_df.drop_duplicates()
    if remove_column_duplicates:
        duplicate_column = st.selectbox(
            "Select Column for Duplicate Removal",
            cleaned_df.columns
        )

        keep_record = st.radio(
            "Keep Record",
            ["first", "last", "Manual Selection"]
        )

        if keep_record == "Manual Selection":
            duplicate_mask = (
                cleaned_df[duplicate_column].notna()
                & cleaned_df.duplicated(
                    subset=[duplicate_column],
                    keep=False
                )
            )

            duplicate_rows = cleaned_df.loc[duplicate_mask]
            rows_to_remove = []

            if duplicate_rows.empty:
                st.info("No duplicate records found.")
            else:
                for value, group in duplicate_rows.groupby(duplicate_column):
                    st.write(f"Duplicate Value: {value}")
                    st.dataframe(group)

                    selected_row = st.selectbox(
                        "Select Row to Keep",
                        options=group.index.tolist(),
                        key=f"keep_{duplicate_column}_{value}"
                    )

                    rows_to_remove.extend(
                        idx for idx in group.index
                        if idx != selected_row
                    )

                if st.button("Apply Manual Duplicate Removal"):
                    cleaned_df = cleaned_df.drop(index=rows_to_remove)
                    st.session_state["cleaned_df"] = cleaned_df.copy()
                    st.success("Duplicate records removed successfully.")

        else:
            duplicate_mask = (
                cleaned_df[duplicate_column].notna()
                & cleaned_df.duplicated(
                    subset=[duplicate_column],
                    keep=keep_record
                )
            )

            cleaned_df = cleaned_df.loc[~duplicate_mask]
    

# Numeric Data Cleaning
    fix_numeric = st.checkbox("Correct Invalid Numeric Values")

    if fix_numeric:
        numeric_column = st.selectbox(
            "Select Column for Numeric Correction",
            cleaned_df.columns
        )

        converted = pd.to_numeric(
            cleaned_df[numeric_column],
            errors="coerce"
        )

        invalid_mask = (
            cleaned_df[numeric_column].notna()
            & converted.isna()
        )

        st.write(
            "Invalid Numeric Values:",
            int(invalid_mask.sum())
        )

        correction_method = st.radio(
            "Numeric Correction Method",
            ["Convert to Missing", "Manual Correction"]
        )

        if correction_method == "Convert to Missing":
            if st.button("Apply Numeric Correction"):
                cleaned_df[numeric_column] = converted
                st.session_state["cleaned_df"] = cleaned_df.copy()
                st.success("Invalid values converted to missing.")

        elif correction_method == "Manual Correction":
            invalid_rows = cleaned_df.loc[invalid_mask]

            if invalid_rows.empty:
                st.info("No invalid numeric values found.")
            else:
                st.dataframe(invalid_rows)

                corrections = {}

                for idx in invalid_rows.index:
                    corrections[idx] = st.number_input(
                        f"Enter correct value for row {idx}",
                        value=None,
                        key=f"numeric_{numeric_column}_{idx}"
                    )

                if st.button("Apply Manual Numeric Correction"):
                    if any(v is None for v in corrections.values()):
                        st.warning("Enter all correct values.")
                    else:
                        for idx, value in corrections.items():
                            converted.loc[idx] = value

                        cleaned_df[numeric_column] = converted
                        st.session_state["cleaned_df"] = cleaned_df.copy()
                        st.success("Numeric values corrected successfully.")
        # Negative Value Correction
    fix_negative = st.checkbox("Correct Negative Values")

    if fix_negative:
        negative_column = st.selectbox(
            "Select Column for Negative Value Correction",
            cleaned_df.columns
        )

        numeric_values = pd.to_numeric(
            cleaned_df[negative_column],
            errors="coerce"
        )

        negative_mask = numeric_values < 0

        st.write(
            "Negative Values:",
            int(negative_mask.sum())
        )

        if st.checkbox("Convert Negative Values to Missing"):
            cleaned_df.loc[
                negative_mask, negative_column
            ] = float("nan")
    handle_missing = st.checkbox("Handle Missing Values")

    if handle_missing:
        missing_column = st.selectbox(
            "Select Column for Missing Values",
            cleaned_df.columns
        )

        st.write(
            "Missing Values:",
            cleaned_df[missing_column].isna().sum()
        )

        methods = [
            "Mode",
            "Custom Value",
            "Remove Missing Rows"
        ]

        if pd.api.types.is_numeric_dtype(
            cleaned_df[missing_column]
        ):
            methods = ["Mean", "Median"] + methods

        method = st.selectbox(
            "Select Cleaning Method",
            methods
        )

        custom_value = None

        if method == "Custom Value":
            if pd.api.types.is_numeric_dtype(cleaned_df[missing_column]):
                custom_value = st.number_input(
                    "Enter Custom Value",
                    value=None
                )
            else:
                custom_value = st.text_input("Enter Custom Value")

        if st.button("Apply Missing Value Correction"):

            if method == "Mean":
                cleaned_df[missing_column] = cleaned_df[missing_column].fillna(
                    cleaned_df[missing_column].mean()
                )

            elif method == "Median":
                cleaned_df[missing_column] = cleaned_df[missing_column].fillna(
                    cleaned_df[missing_column].median()
                )

            elif method == "Mode":
                mode_value = cleaned_df[missing_column].mode()

                if not mode_value.empty:
                    cleaned_df[missing_column] = cleaned_df[missing_column].fillna(
                        mode_value.iloc[0]
                    )

            elif method == "Custom Value":
                if custom_value is not None and custom_value != "":
                    cleaned_df[missing_column] = cleaned_df[missing_column].fillna(
                        custom_value
                    )

            elif method == "Remove Missing Rows":
                cleaned_df = cleaned_df.dropna(
                    subset=[missing_column]
                )

            st.session_state["cleaned_df"] = cleaned_df.copy()

            remaining = cleaned_df[missing_column].isna().sum()

            if remaining == 0:
                st.success("Missing values handled successfully.")
            else:
                st.warning("Some missing values still remain.")

            st.write("Remaining Missing Values:", int(remaining))
        # Manual Value Correction
    st.subheader("Manual Value Correction")

    if st.checkbox("Enable Manual Correction"):
        if not cleaned_df.empty:
            selected_row = st.selectbox(
                "Select Row Index",
                cleaned_df.index
            )

            selected_column = st.selectbox(
                "Select Column to Correct",
                cleaned_df.columns
            )

            st.write(
                "Current Value:",
                cleaned_df.at[selected_row, selected_column]
            )

            new_value = st.text_input("Enter Correct Value")

            if st.button("Apply Manual Correction"):
                try:
                    if pd.api.types.is_numeric_dtype(
                        cleaned_df[selected_column]
                    ):
                        corrected_value = pd.to_numeric(new_value)
                    else:
                        corrected_value = new_value

                    cleaned_df.at[
                        selected_row, selected_column
                    ] = corrected_value

                    st.session_state["cleaned_df"] = cleaned_df.copy()
                    st.success("Value corrected successfully!")

                except (ValueError, TypeError):
                    st.error("Enter a valid value for this column.")
    st.subheader("Cleaned Dataset Preview")
    st.dataframe(cleaned_df)


    st.metric("Original Rows", len(df))
    st.metric("Cleaned Rows", len(cleaned_df))
    st.metric("Removed Rows", len(df) - len(cleaned_df))

    st.download_button(
        label="Download Cleaned Dataset",
        data=cleaned_df.to_csv(index=False),
        file_name="cleaned_data.csv",
        mime="text/csv"
    )
    if st.button("Revalidate Cleaned Data"):
        cleaned_errors = validate_data(cleaned_df)
        st.subheader("Cleaned Data Quality Report")
        st.metric("Total Errors", len(cleaned_errors))
        st.dataframe(cleaned_errors)
    st.header("Exploratory Data Analysis (EDA)") 

    st.subheader("Dataset Overview")
    st.metric("Total Rows", cleaned_df.shape[0])
    st.metric("Total Columns", cleaned_df.shape[1])

    st.subheader("Summary Statistics")
    st.dataframe(cleaned_df.describe(include="all"))