
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# -----------------------------
# PAGE CONFIGURATION
# -----------------------------
st.set_page_config(
    page_title="HR Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("HR Analytics Dashboard")
st.caption(
    "Workforce trends, employee attrition and HR insights | "
    "Simulated educational dataset"
)

# -----------------------------
# LOAD DATA
# -----------------------------
uploaded_file = st.sidebar.file_uploader(
    "Upload cleaned HR dataset (CSV)",
    type=["csv"]
)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
elif Path("week1_hr_cleaned_dataset.csv").exists():
    df = pd.read_csv("week1_hr_cleaned_dataset.csv")
else:
    st.error("Please upload your cleaned HR CSV dataset.")
    st.stop()

# -----------------------------
# DATA VALIDATION
# -----------------------------
required_columns = [
    "Attrition", "Department", "Age",
    "MonthlyIncome", "YearsAtCompany", "OverTime"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    st.error(f"Missing required columns: {missing_columns}")
    st.stop()

df["Attrition"] = df["Attrition"].astype(str).str.strip().str.title()

for col in ["Age", "MonthlyIncome", "YearsAtCompany"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=[
    "Attrition", "Department", "Age",
    "MonthlyIncome", "YearsAtCompany"
])

# -----------------------------
# SIDEBAR FILTERS
# -----------------------------
st.sidebar.header("Dashboard Filters")

departments = sorted(df["Department"].dropna().unique())

selected_departments = st.sidebar.multiselect(
    "Select Department",
    departments,
    default=departments
)

if "Gender" in df.columns:
    genders = sorted(df["Gender"].dropna().unique())
    selected_genders = st.sidebar.multiselect(
        "Select Gender",
        genders,
        default=genders
    )
else:
    selected_genders = None

filtered_df = df[
    df["Department"].isin(selected_departments)
].copy()

if selected_genders is not None:
    filtered_df = filtered_df[
        filtered_df["Gender"].isin(selected_genders)
    ]

if filtered_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# -----------------------------
# KPI CALCULATIONS
# -----------------------------
total_employees = len(filtered_df)

employees_left = (
    filtered_df["Attrition"] == "Yes"
).sum()

attrition_rate = (
    employees_left / total_employees
) * 100

average_age = filtered_df["Age"].mean()

average_tenure = filtered_df["YearsAtCompany"].mean()

# -----------------------------
# KPI DISPLAY
# -----------------------------
st.subheader("Key HR Indicators")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Employees", f"{total_employees:,}")
c2.metric("Employees Left", f"{employees_left:,}")
c3.metric("Attrition Proportion", f"{attrition_rate:.2f}%")
c4.metric("Average Tenure", f"{average_tenure:.2f} years")

st.caption(
    "Attrition proportion = records marked Attrition = Yes "
    "divided by filtered employee records. It is not an annualized rate."
)

st.divider()

# -----------------------------
# DEPARTMENT ATTRITION
# -----------------------------
st.subheader("1. Department-wise Attrition")

department_data = (
    filtered_df.groupby("Department")
    .agg(
        Employees=("Attrition", "size"),
        Employees_Left=(
            "Attrition",
            lambda x: (x == "Yes").sum()
        )
    )
    .reset_index()
)

department_data["Attrition_Rate"] = (
    department_data["Employees_Left"] /
    department_data["Employees"] * 100
)

fig1 = px.bar(
    department_data,
    x="Department",
    y="Attrition_Rate",
    color="Department",
    text=department_data["Attrition_Rate"].round(1),
    title="Attrition Proportion by Department",
    labels={
        "Attrition_Rate": "Attrition proportion (%)",
        "Department": "Department"
    }
)

st.plotly_chart(fig1, use_container_width=True)

# -----------------------------
# OVERTIME ANALYSIS
# -----------------------------
st.subheader("2. Overtime and Attrition")

if "OverTime" in filtered_df.columns:
    overtime_data = (
        filtered_df.groupby("OverTime")
        .agg(
            Employees=("Attrition", "size"),
            Employees_Left=(
                "Attrition",
                lambda x: (x == "Yes").sum()
            )
        )
        .reset_index()
    )

    overtime_data["Attrition_Rate"] = (
        overtime_data["Employees_Left"] /
        overtime_data["Employees"] * 100
    )

    fig2 = px.bar(
        overtime_data,
        x="OverTime",
        y="Attrition_Rate",
        color="OverTime",
        text=overtime_data["Attrition_Rate"].round(1),
        title="Attrition Proportion by Overtime Status",
        labels={
            "OverTime": "Overtime",
            "Attrition_Rate": "Attrition proportion (%)"
        }
    )

    st.plotly_chart(fig2, use_container_width=True)

# -----------------------------
# AGE DISTRIBUTION
# -----------------------------
st.subheader("3. Employee Age Distribution")

fig3 = px.histogram(
    filtered_df,
    x="Age",
    color="Attrition",
    nbins=15,
    barmode="overlay",
    title="Age Distribution by Attrition Status",
    labels={
        "Age": "Employee Age",
        "count": "Number of Employees"
    }
)

st.plotly_chart(fig3, use_container_width=True)

# -----------------------------
# MONTHLY INCOME ANALYSIS
# -----------------------------
st.subheader("4. Monthly Income Analysis")

fig4 = px.box(
    filtered_df,
    x="Attrition",
    y="MonthlyIncome",
    color="Attrition",
    title="Monthly Income by Attrition Status",
    labels={
        "Attrition": "Attrition Status",
        "MonthlyIncome": "Monthly Income (simulated units)"
    }
)

st.plotly_chart(fig4, use_container_width=True)

# -----------------------------
# EMPLOYEE TENURE
# -----------------------------
st.subheader("5. Employee Tenure Analysis")

fig5 = px.histogram(
    filtered_df,
    x="YearsAtCompany",
    color="Attrition",
    nbins=15,
    barmode="overlay",
    title="Years at Company by Attrition Status",
    labels={
        "YearsAtCompany": "Years at Company",
        "count": "Number of Employees"
    }
)

st.plotly_chart(fig5, use_container_width=True)

# -----------------------------
# JOB ROLE ANALYSIS
# -----------------------------
if "JobRole" in filtered_df.columns:
    st.subheader("6. Job Role-wise Attrition")

    role_data = (
        filtered_df.groupby("JobRole")
        .agg(
            Employees=("Attrition", "size"),
            Employees_Left=(
                "Attrition",
                lambda x: (x == "Yes").sum()
            )
        )
        .reset_index()
    )

    role_data["Attrition_Rate"] = (
        role_data["Employees_Left"] /
        role_data["Employees"] * 100
    )

    fig6 = px.bar(
        role_data.sort_values("Attrition_Rate"),
        x="Attrition_Rate",
        y="JobRole",
        orientation="h",
        color="Attrition_Rate",
        title="Attrition Proportion by Job Role",
        labels={
            "Attrition_Rate": "Attrition proportion (%)",
            "JobRole": "Job Role"
        }
    )

    st.plotly_chart(fig6, use_container_width=True)

# -----------------------------
# DATA SUMMARY
# -----------------------------
st.subheader("HR Data Summary")

st.dataframe(
    filtered_df.describe(include="all").T,
    use_container_width=True
)

st.download_button(
    "Download Filtered HR Data",
    data=filtered_df.to_csv(index=False).encode("utf-8"),
    file_name="filtered_hr_data.csv",
    mime="text/csv"
)

st.info(
    "This dashboard uses simulated employee data for educational "
    "purposes. The charts show associations and patterns, not causes."
)

st.caption("HR Analytics Internship | Week 3: Data Visualization & Reporting")
