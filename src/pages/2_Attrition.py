import streamlit as st
import plotly.express as px
import pandas as pd
from reports import (
    get_attrition_analysis,
    get_all_departments
)

st.set_page_config(page_title="Attrition Analysis", page_icon="🚪", layout="wide")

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

st.title("Attrition Analysis")
st.caption("Insights into monthly resignations, exits, and attrition rate percentages by department.")

st.markdown("---")

df_attrition = get_attrition_analysis(dept_filter)

if not df_attrition.empty:
    # Fill NaN or None values for display
    df_attrition["attrition_rate_pct"] = df_attrition["attrition_rate_pct"].fillna(0.00)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Departmental Attrition Rate Trend")
        
        # Sort chronologically for charting
        df_sorted = df_attrition.sort_values(by="month")
        
        fig_trend = px.line(
            df_sorted,
            x="month",
            y="attrition_rate_pct",
            color="department_name",
            labels={"month": "Month", "attrition_rate_pct": "Attrition Rate (%)", "department_name": "Department"},
            title="Monthly Attrition Rate (%) by Department",
            markers=True
        )
        fig_trend.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=True, gridcolor="#eef2f6", tickangle=45),
            yaxis=dict(showgrid=True, gridcolor="#eef2f6")
        )
        st.plotly_chart(fig_trend, use_container_width=True)
        
    with col2:
        st.subheader("Total Resignations by Department")
        
        # Aggregate total resignations in the 2 year window
        df_agg = df_attrition.groupby("department_name")["resignations_count"].sum().reset_index()
        
        fig_pie = px.pie(
            df_agg,
            names="department_name",
            values="resignations_count",
            title="Distribution of Total Resignations",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    st.markdown("---")
    st.subheader("Detailed Attrition Report")
    st.dataframe(
        df_attrition[["month", "department_name", "resignations_count", "attrition_rate_pct"]],
        use_container_width=True,
        hide_index=True
    )
    with st.expander("Show raw data"):
        st.dataframe(df_attrition, use_container_width=True)
else:
    st.info("No attrition logs found matching filters.")
