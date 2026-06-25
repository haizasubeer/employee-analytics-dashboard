import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from reports import (
    get_department_summary,
    get_top_performers,
    get_attrition_analysis,
    get_all_departments
)

# Set Page Config
st.set_page_config(
    page_title="Employee Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium Styling
st.markdown("""
    <style>
        /* Main page adjustments */
        .main {
            padding: 2rem;
        }
        /* Custom Header styling */
        .header-container {
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            padding: 2.5rem;
            border-radius: 16px;
            color: white;
            margin-bottom: 2rem;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        }
        .header-title {
            font-size: 2.5rem;
            font-weight: 800;
            margin: 0;
            font-family: 'Outfit', 'Inter', sans-serif;
        }
        .header-subtitle {
            font-size: 1.1rem;
            opacity: 0.9;
            margin-top: 0.5rem;
        }
        /* Stat Card styling */
        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #eef2f6;
            border-radius: 12px;
            padding: 1.25rem;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03);
            transition: transform 0.2s, box-shadow 0.2s;
        }
        div[data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(0, 0, 0, 0.06);
        }
    </style>
""", unsafe_allow_html=True)

# App Header
st.markdown("""
    <div class="header-container">
        <h1 class="header-title">Employee Analytics Dashboard</h1>
        <p class="header-subtitle">Real-time HR Performance, Attrition, and Financial Utilization Reporting</p>
    </div>
""", unsafe_allow_html=True)

# Initialize Sidebar
st.sidebar.title("Navigation & Filters")
st.sidebar.caption("Filter data dynamically across all pages.")

# Fetch Departments list for Sidebar multiselect
try:
    all_depts = get_all_departments()
except Exception as e:
    st.error("Could not connect to the database. Have you created the database and run the seed script?")
    st.info("Ensure your MySQL server is running, the credentials in `.env` are correct, and run `python database/seed_data.py`.")
    st.stop()

# Sidebar: Global Department Filter
selected_depts = st.sidebar.multiselect(
    "Select Departments",
    options=all_depts,
    default=[],
    help="Leave empty to select all departments."
)

# Convert empty selection to None to represent "all departments"
dept_filter = selected_depts if selected_depts else None

# Helper to fetch data with caching
@st.cache_data
def load_cached_dept_summary(depts):
    return get_department_summary(depts)

@st.cache_data
def load_cached_top_performers(depts):
    return get_top_performers(depts)

@st.cache_data
def load_cached_attrition(depts):
    return get_attrition_analysis(depts)

# Load data
df_summary = load_cached_dept_summary(dept_filter)
df_attrition = load_cached_attrition(dept_filter)
df_top = load_cached_top_performers(dept_filter)

# Check if data exists
if df_summary.empty:
    st.warning("No data found matching the current department filter.")
    st.stop()

# KPI Metric Cards
# Calculate overall KPIs
total_headcount = int(df_summary["headcount"].sum())
total_depts     = int(df_summary["department_name"].nunique()) if "department_name" in df_summary.columns else len(df_summary)
avg_salary      = df_summary["average_salary"].mean()
avg_rating      = df_summary["average_performance_rating"].mean()
rating_pct      = (avg_rating / 5.0) * 100

# Calculate Attrition Rate
if not df_attrition.empty:
    latest_month         = df_attrition["month"].max()
    df_latest_attrition  = df_attrition[df_attrition["month"] == latest_month]
    avg_attrition        = df_latest_attrition["attrition_rate_pct"].mean()
else:
    avg_attrition = 0.00

attrition_color  = "#22c55e" if avg_attrition < 2.0 else "#f97316" if avg_attrition < 4.0 else "#ef4444"
attrition_label  = "✅ On Target" if avg_attrition < 2.0 else "⚠️ Watch" if avg_attrition < 4.0 else "🚨 High Risk"
attrition_display = f"{avg_attrition:.2f}%" if avg_attrition > 0 else "N/A"

star_filled  = int(round(avg_rating))
stars_html   = "".join(["⭐" if i < star_filled else "☆" for i in range(5)])
rating_bar_w = f"{rating_pct:.1f}%"

st.markdown(f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
  .kpi-grid {{ display: flex; gap: 1.2rem; margin-bottom: 2rem; }}
  .kpi-card {{
      flex: 1; border-radius: 18px; padding: 1.6rem 1.4rem 1.3rem;
      color: white; position: relative; overflow: hidden;
      box-shadow: 0 8px 28px rgba(0,0,0,0.18);
      font-family: 'Inter', sans-serif;
      transition: transform .2s, box-shadow .2s;
  }}
  .kpi-card:hover {{ transform: translateY(-4px); box-shadow: 0 14px 36px rgba(0,0,0,0.24); }}
  .kpi-card::before {{
      content: ''; position: absolute; top: -30px; right: -30px;
      width: 120px; height: 120px; border-radius: 50%;
      background: rgba(255,255,255,0.1);
  }}
  .kpi-icon  {{ font-size: 2.4rem; margin-bottom: .5rem; display: block; }}
  .kpi-label {{ font-size: .78rem; font-weight: 600; letter-spacing: .06em;
                text-transform: uppercase; opacity: .85; margin-bottom: .25rem; }}
  .kpi-value {{ font-size: 2.1rem; font-weight: 800; line-height: 1.1; margin-bottom: .35rem; }}
  .kpi-sub   {{ font-size: .82rem; opacity: .8; }}
  .kpi-badge {{
      display: inline-block; margin-top: .55rem; padding: .18rem .7rem;
      border-radius: 999px; background: rgba(255,255,255,0.22);
      font-size: .75rem; font-weight: 700; letter-spacing: .04em;
  }}
  .progress-track {{
      background: rgba(255,255,255,0.25); border-radius: 99px;
      height: 6px; margin-top: .6rem; overflow: hidden;
  }}
  .progress-fill {{
      height: 100%; border-radius: 99px; background: rgba(255,255,255,0.85);
  }}
</style>

<div class="kpi-grid">

  <!-- Card 1: Total Employees -->
  <div class="kpi-card" style="background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);">
    <span class="kpi-icon">👥</span>
    <div class="kpi-label">Total Employees</div>
    <div class="kpi-value">{total_headcount:,}</div>
    <div class="kpi-sub">Across {total_depts} departments</div>
    <span class="kpi-badge">Active Workforce</span>
  </div>

  <!-- Card 2: Avg Performance Rating -->
  <div class="kpi-card" style="background: linear-gradient(135deg, #7c3aed 0%, #a855f7 100%);">
    <span class="kpi-icon">🏆</span>
    <div class="kpi-label">Avg Performance Rating</div>
    <div class="kpi-value">{avg_rating:.2f} <span style="font-size:1rem;opacity:.8">/ 5.0</span></div>
    <div class="kpi-sub">{stars_html}</div>
    <div class="progress-track"><div class="progress-fill" style="width:{rating_bar_w};"></div></div>
  </div>

  <!-- Card 3: Avg Salary -->
  <div class="kpi-card" style="background: linear-gradient(135deg, #065f46 0%, #059669 100%);">
    <span class="kpi-icon">💰</span>
    <div class="kpi-label">Average Annual Salary</div>
    <div class="kpi-value">${avg_salary:,.0f}</div>
    <div class="kpi-sub">Company-wide mean compensation</div>
    <span class="kpi-badge">USD / Year</span>
  </div>

  <!-- Card 4: Monthly Attrition Rate -->
  <div class="kpi-card" style="background: linear-gradient(135deg, #92400e 0%, #d97706 100%);">
    <span class="kpi-icon">📉</span>
    <div class="kpi-label">Monthly Attrition Rate</div>
    <div class="kpi-value">{attrition_display}</div>
    <div class="kpi-sub">Target threshold: &lt; 2.0%</div>
    <span class="kpi-badge" style="background:{attrition_color};">{attrition_label}</span>
  </div>

</div>
""", unsafe_allow_html=True)

st.markdown("---")

# Main Dashboard Visuals
col_left, col_right = st.columns([3, 2])

with col_left:
    st.subheader("Department Headcount & Compensation")
    
    # Headcount Horizontal Bar Chart
    fig_headcount = px.bar(
        df_summary,
        x="headcount",
        y="department_name",
        orientation="h",
        color="average_salary",
        labels={"headcount": "Headcount", "department_name": "Department", "average_salary": "Avg Salary ($)"},
        color_continuous_scale=px.colors.sequential.Viridis,
        text_auto=True
    )
    fig_headcount.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(showgrid=True, gridcolor="#eef2f6"),
        yaxis=dict(categoryorder="total ascending")
    )
    st.plotly_chart(fig_headcount, use_container_width=True)

with col_right:
    st.subheader("Department Ratings Comparison")
    
    # Radar or Bar Chart for Ratings
    fig_rating = px.bar(
        df_summary,
        x="department_name",
        y="average_performance_rating",
        labels={"department_name": "Department", "average_performance_rating": "Avg Rating"},
        color="average_performance_rating",
        color_continuous_scale=px.colors.sequential.Plasma
    )
    fig_rating.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(tickangle=45),
        yaxis=dict(showgrid=True, gridcolor="#eef2f6", range=[0, 5])
    )
    st.plotly_chart(fig_rating, use_container_width=True)

st.markdown("---")

# Top Performers List (Snippet)
st.subheader("Top Performers Overview")
st.caption("Top 5 employees by average performance rating over the last year")
if not df_top.empty:
    st.dataframe(
        df_top.head(5)[["employee_name", "job_title", "department_name", "manager_name", "average_rating"]],
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No performance reviews found in the last year.")

# Footer
st.markdown("""
    <div style="text-align: center; margin-top: 3rem; color: #a3b8cc; font-size: 0.85rem;">
        HR Performance Reporting System | College Database Project Evaluation
    </div>
""", unsafe_allow_html=True)
