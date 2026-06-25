import os
import pandas as pd
from db import run_query

# Base directory for SQL reports
REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "sql", "reports")

def _apply_department_filter(sql_file, dept_column, departments=None):
    """
    Helper function to load a SQL query and wrap it in a subquery to apply
    a secure department filter (single or multiselect) using parameterized placeholders.
    """
    sql_path = os.path.join(REPORTS_DIR, sql_file)
    with open(sql_path, "r", encoding="utf-8") as f:
        original_sql = f.read().strip().rstrip(';')
        
    if not departments:
        # No filter applied, run the query as is
        return run_query(sql_path)
        
    # Wrap original query in a subquery to apply the department filter cleanly and securely
    if isinstance(departments, str):
        departments = [departments]
        
    # Generate placeholders (e.g., %s, %s, %s)
    placeholders = ", ".join(["%s"] * len(departments))
    
    # We build the wrapped SQL. This is safe because we only append a secure WHERE IN clause with placeholders.
    # The actual department values are passed as query parameters.
    wrapped_sql = f"""
    SELECT * FROM (
        {original_sql}
    ) AS report_base
    WHERE report_base.{dept_column} IN ({placeholders})
    """
    
    # Execute with parameters using the DB layer
    # Since run_query takes a file path, we can either write a temp file or adapt run_query.
    # To keep it simple, we can write a function in db.py to execute raw SQL, but run_query is fine 
    # if we execute it directly from connection. Let's import get_connection from db.py and run it.
    from db import get_connection
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(wrapped_sql, tuple(departments))
        rows = cursor.fetchall()
        columns = cursor.column_names
        cursor.close()
        return pd.DataFrame(rows, columns=columns)
    finally:
        conn.close()

def get_department_summary(departments=None):
    """
    Report 1: Department-wise headcount, average salary, and average rating.
    """
    return _apply_department_filter("01_department_summary.sql", "department_name", departments)

def get_top_performers(departments=None):
    """
    Report 2: Top 10 performers over the last year.
    """
    return _apply_department_filter("02_top_performers.sql", "department_name", departments)

def get_attrition_analysis(departments=None):
    """
    Report 3: Monthly resignation count and attrition rate.
    """
    return _apply_department_filter("03_attrition_analysis.sql", "department_name", departments)

def get_manager_span(departments=None):
    """
    Report 4: Manager span of control.
    """
    return _apply_department_filter("04_manager_span.sql", "manager_department", departments)

def get_salary_growth(departments=None):
    """
    Report 5: Salary growth trend per employee.
    """
    return _apply_department_filter("05_salary_growth.sql", "department_name", departments)

def get_attendance_performance(departments=None):
    """
    Report 6: Attendance vs. performance correlation.
    """
    return _apply_department_filter("06_attendance_performance.sql", "department_name", departments)

def get_project_workload(departments=None):
    """
    Report 7: Project workload report.
    """
    return _apply_department_filter("07_project_workload.sql", "department_name", departments)

def get_budget_utilization(departments=None):
    """
    Report 8: Department budget utilization.
    """
    return _apply_department_filter("08_budget_utilization.sql", "department_name", departments)

def get_yoy_growth():
    """
    Report 9: Year-over-year headcount and performance rating trends (Company-wide).
    """
    sql_path = os.path.join(REPORTS_DIR, "09_yoy_growth.sql")
    return run_query(sql_path)

def get_rating_distribution(departments=None):
    """
    Report 10: Performance rating distribution per department.
    """
    return _apply_department_filter("10_rating_distribution.sql", "department_name", departments)

def get_all_departments():
    """
    Utility function to retrieve a list of all department names for sidebar filters.
    """
    from db import get_connection
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT department_name FROM departments ORDER BY department_name")
        rows = cursor.fetchall()
        cursor.close()
        return [row[0] for row in rows]
    finally:
        conn.close()
