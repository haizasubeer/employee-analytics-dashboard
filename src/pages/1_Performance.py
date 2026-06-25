import streamlit as st
import plotly.express as px
import pandas as pd
from reports import (
    get_top_performers,
    get_manager_span,
    get_rating_distribution,
    get_all_departments
)

st.set_page_config(page_title="Performance Analytics", page_icon="📈", layout="wide")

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

st.title("Performance Analytics")
st.caption("Insights into top performers, rating distributions, and manager span of control.")

st.markdown("---")

# Row 1: Top 10 Performers & Rating Distribution
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Top 10 Performers (Last Year)")
    df_top = get_top_performers(dept_filter)
    if not df_top.empty:
        st.dataframe(
            df_top[["employee_name", "job_title", "department_name", "manager_name", "average_rating", "average_goals_met_pct"]],
            use_container_width=True,
            hide_index=True
        )
        with st.expander("Show raw data"):
            st.dataframe(df_top, use_container_width=True)
    else:
        st.info("No top performers found matching filters.")

with col2:
    st.subheader("Rating Distribution per Department")
    df_dist = get_rating_distribution(dept_filter)
    if not df_dist.empty:
        # Convert rating to categorical/string for cleaner chart discrete colors
        df_dist["rating"] = df_dist["rating"].astype(str)
        fig_dist = px.bar(
            df_dist,
            x="department_name",
            y="review_count",
            color="rating",
            title="Review Counts by Rating Bucket (1-5)",
            labels={"review_count": "Number of Reviews", "department_name": "Department", "rating": "Rating Bucket"},
            color_discrete_sequence=px.colors.qualitative.Safe,
            barmode="stack"
        )
        fig_dist.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor="#eef2f6")
        )
        st.plotly_chart(fig_dist, use_container_width=True)
        with st.expander("Show raw data"):
            st.dataframe(df_dist, use_container_width=True)
    else:
        st.info("No rating data available.")

st.markdown("---")

# Row 2: Manager Span of Control
st.subheader("Manager Span of Control & Team Performance")
st.caption("Headcount of direct reports and average team ratings per active manager.")

df_manager = get_manager_span(dept_filter)
if not df_manager.empty:
    col_chart, col_table = st.columns([1, 1])
    
    with col_chart:
        fig_manager = px.scatter(
            df_manager,
            x="direct_reports_count",
            y="average_team_rating",
            size="direct_reports_count",
            color="manager_department",
            hover_name="manager_name",
            labels={
                "direct_reports_count": "Span of Control (Direct Reports)",
                "average_team_rating": "Avg Team Rating",
                "manager_department": "Department"
            },
            title="Span of Control vs. Team Rating",
            size_max=30
        )
        fig_manager.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=True, gridcolor="#eef2f6"),
            yaxis=dict(showgrid=True, gridcolor="#eef2f6")
        )
        st.plotly_chart(fig_manager, use_container_width=True)
        
    with col_table:
        st.dataframe(
            df_manager[["manager_name", "manager_title", "manager_department", "direct_reports_count", "average_team_rating"]],
            use_container_width=True,
            hide_index=True
        )
        with st.expander("Show raw data"):
            st.dataframe(df_manager, use_container_width=True)
else:
    st.info("No manager span-of-control records found.")
