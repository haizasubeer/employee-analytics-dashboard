import streamlit as st
import plotly.express as px
import pandas as pd
from reports import (
    get_department_summary,
    get_all_departments
)

st.set_page_config(page_title="Departments Overview", page_icon="🏢", layout="wide")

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

st.title("Departments Analysis")
st.caption("Detailed breakdown of headcounts, average compensation, locations, and overall performance ratings per department.")

st.markdown("---")

df_dept = get_department_summary(dept_filter)

if not df_dept.empty:
    # KPI metrics for the selected departments
    total_depts = len(df_dept)
    total_headcount = int(df_dept["headcount"].sum())
    avg_salary_global = df_dept["average_salary"].mean()
    avg_rating_global = df_dept["average_performance_rating"].mean()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Departments Count", f"{total_depts}")
    with col2:
        st.metric("Total Headcount", f"{total_headcount:,}")
    with col3:
        st.metric("Average Salary (All Selected)", f"${avg_salary_global:,.2f}")
    with col4:
        st.metric("Average Rating (All Selected)", f"{avg_rating_global:.2f} / 5.0")
        
    st.markdown("---")
    
    col_left, col_right = st.columns([1, 1])
    
    with col_left:
        st.subheader("Headcount Distribution")
        fig_headcount = px.bar(
            df_dept,
            x="department_name",
            y="headcount",
            color="location",
            labels={"headcount": "Headcount", "department_name": "Department", "location": "Location"},
            title="Headcount by Department & Location",
            color_discrete_sequence=px.colors.qualitative.Dark2
        )
        fig_headcount.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor="#eef2f6")
        )
        st.plotly_chart(fig_headcount, use_container_width=True)
        
    with col_right:
        st.subheader("Salary vs. Performance Correlation")
        fig_scatter = px.scatter(
            df_dept,
            x="average_salary",
            y="average_performance_rating",
            size="headcount",
            color="department_name",
            labels={
                "average_salary": "Average Salary ($)",
                "average_performance_rating": "Average Rating",
                "department_name": "Department"
            },
            title="Salary vs. Rating (Size = Headcount)",
            size_max=40
        )
        fig_scatter.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=True, gridcolor="#eef2f6"),
            yaxis=dict(showgrid=True, gridcolor="#eef2f6")
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        
    st.markdown("---")
    st.subheader("Detailed Department Summary Table")
    st.dataframe(
        df_dept[["department_name", "location", "headcount", "average_salary", "average_performance_rating"]],
        use_container_width=True,
        hide_index=True
    )
    with st.expander("Show raw data"):
        st.dataframe(df_dept, use_container_width=True)
else:
    st.info("No department summary records found.")
