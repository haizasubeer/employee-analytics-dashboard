import streamlit as st
import plotly.express as px
import pandas as pd
from reports import (
    get_attendance_performance,
    get_project_workload,
    get_all_departments
)

st.set_page_config(page_title="Attendance & Workload", page_icon="📅", layout="wide")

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

st.title("Attendance & Project Workloads")
st.caption("Identify employee workload allocation and explore correlations between attendance rates and performance ratings.")

st.markdown("---")

# Row 1: Attendance vs Performance Correlation
st.subheader("Attendance & Performance Anomalies")
st.caption("Employees flagged with anomalous correlations between their attendance percentage and performance rating.")

df_correlation = get_attendance_performance(dept_filter)

if not df_correlation.empty:
    col_chart, col_table = st.columns([1, 1])
    
    with col_chart:
        fig_scatter = px.scatter(
            df_correlation,
            x="attendance_pct",
            y="average_rating",
            color="correlation_flag",
            hover_name="employee_name",
            labels={
                "attendance_pct": "Attendance Rate (%)",
                "average_rating": "Avg Performance Rating",
                "correlation_flag": "Category Flag"
            },
            color_discrete_map={
                "Low Attendance, High Performer": "#e74c3c", # Red for high efficiency/outlier
                "High Attendance, Low Performer": "#f39c12", # Orange for presenteeism
                "Consistent": "#2ecc71"
            },
            title="Attendance Rate vs. Performance Rating"
        )
        fig_scatter.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=True, gridcolor="#eef2f6", range=[50, 100]),
            yaxis=dict(showgrid=True, gridcolor="#eef2f6", range=[0.8, 5.2])
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        
    with col_table:
        st.dataframe(
            df_correlation[["employee_name", "job_title", "department_name", "attendance_pct", "average_rating", "correlation_flag"]],
            use_container_width=True,
            hide_index=True
        )
        with st.expander("Show raw data"):
            st.dataframe(df_correlation, use_container_width=True)
else:
    st.info("No attendance-performance anomalies flagged for the selected departments.")

st.markdown("---")

# Row 2: Project Workloads & Over-allocation
st.subheader("Project Workloads & Overallocation Analysis")
st.caption("Active projects count and weekly hours allocated per employee. Highlights employees exceeded 40 hours/week.")

df_workload = get_project_workload(dept_filter)

if not df_workload.empty:
    fig_workload = px.bar(
        df_workload,
        x="employee_name",
        y="total_hours_allocated",
        color="active_projects_count",
        labels={"employee_name": "Employee", "total_hours_allocated": "Total Hours/Week Allocated", "active_projects_count": "Active Projects"},
        title="Weekly Hours Allocated per Employee (>40 Hours)",
        color_continuous_scale=px.colors.sequential.Sunset
    )
    fig_workload.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False, tickangle=45),
        yaxis=dict(showgrid=True, gridcolor="#eef2f6")
    )
    
    col_chart2, col_table2 = st.columns([1, 1])
    with col_chart2:
        st.plotly_chart(fig_workload, use_container_width=True)
    with col_table2:
        st.dataframe(
            df_workload[["employee_name", "department_name", "active_projects_count", "total_hours_allocated", "workload_status"]],
            use_container_width=True,
            hide_index=True
        )
        with st.expander("Show raw data"):
            st.dataframe(df_workload, use_container_width=True)
else:
    st.success("Great! No employees are currently over-allocated (>40 hours/week) in active projects.")
