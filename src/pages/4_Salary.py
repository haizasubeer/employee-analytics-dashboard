import streamlit as st
import plotly.express as px
import pandas as pd
from reports import (
    get_salary_growth,
    get_budget_utilization,
    get_all_departments
)

st.set_page_config(page_title="Salary & Budgeting", page_icon="💵", layout="wide")

# Persistent global department filter in sidebar
st.sidebar.title("Navigation & Filters")
all_depts = get_all_departments()
selected_depts = st.sidebar.multiselect(
    "Select Departments",
    options=all_depts,
    default=st.session_state.get("global_dept_filter", []),
    key="global_dept_filter"
)

dept_filter = selected_depts if selected_depts else None

st.title("Salary Trends & Budget Utilization")
st.caption("Insights into employee salary growth and department-wise budget consumption.")

st.markdown("---")

# Row 1: Budget Utilization
st.subheader("Department Budget Utilization")
st.caption("Comparison between departmental allocated budget and actual active employee salary spend.")

df_budget = get_budget_utilization(dept_filter)

if not df_budget.empty:
    col_chart, col_table = st.columns([1, 1])
    
    with col_chart:
        # Grouped bar chart comparing budget vs spend
        fig_budget = px.bar(
            df_budget,
            x="department_name",
            y=["department_budget", "total_salary_spend"],
            barmode="group",
            labels={"value": "Amount ($)", "variable": "Budget Type", "department_name": "Department"},
            title="Allocated Budget vs. Total Salary Spend",
            color_discrete_sequence=["#2980b9", "#2ecc71"]
        )
        fig_budget.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor="#eef2f6")
        )
        st.plotly_chart(fig_budget, use_container_width=True)
        
    with col_table:
        st.dataframe(
            df_budget[["department_name", "department_budget", "total_salary_spend", "remaining_budget", "utilization_pct", "budget_status"]],
            use_container_width=True,
            hide_index=True
        )
        with st.expander("Show raw data"):
            st.dataframe(df_budget, use_container_width=True)
else:
    st.info("No budgeting data found matching filters.")

st.markdown("---")

# Row 2: Salary Growth
st.subheader("Salary Growth Trends (YoY)")
st.caption("Employees showing high growth in salary compared to their salary one year ago.")

df_growth = get_salary_growth(dept_filter)

if not df_growth.empty:
    fig_growth = px.bar(
        df_growth.head(15), # Top 15 growth
        x="growth_percentage",
        y="employee_name",
        orientation="h",
        color="change_reason",
        labels={"growth_percentage": "Growth (%)", "employee_name": "Employee", "change_reason": "Reason"},
        title="Top 15 Employee Salary Growth % and Change Reason",
        color_discrete_sequence=px.colors.qualitative.Bold
    )
    fig_growth.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=True, gridcolor="#eef2f6"),
        yaxis=dict(categoryorder="total ascending")
    )
    
    col_chart2, col_table2 = st.columns([1, 1])
    with col_chart2:
        st.plotly_chart(fig_growth, use_container_width=True)
    with col_table2:
        st.dataframe(
            df_growth[["employee_name", "department_name", "current_salary", "salary_one_year_ago", "growth_percentage", "change_reason"]],
            use_container_width=True,
            hide_index=True
        )
        with st.expander("Show raw data"):
            st.dataframe(df_growth, use_container_width=True)
else:
    st.info("No salary growth history available for current filters.")
