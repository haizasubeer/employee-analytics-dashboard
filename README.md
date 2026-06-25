# Employee Analytics Dashboard (HR Performance Reporting System)

An interactive, premium-designed HR analytics dashboard that visualizes employee performance, attrition trends, project workloads, salary history, and department budgets. Built as a normalized relational database (3NF) in MySQL 8.x with complex reports, custom query parameters, and a multi-page Python Streamlit frontend.

---

## Technical Stack

- **Database**: MySQL 8.x
- **Data Querying & Processing**: Python 3.11+, `mysql-connector-python` (raw SQL execution - no ORM), `pandas`
- **Dashboard Interface**: Streamlit
- **Visualizations**: Plotly (custom color themes)
- **Configuration**: `python-dotenv` for database credentials

---

## Repository Structure

```text
/database
  schema.sql            # Table definitions, constraints, indexes
  seed_data.py          # Python seed generator using Faker (fixed seed)
/sql/reports
  01_department_summary.sql
  ...
  10_rating_distribution.sql
/src
  db.py                 # Core database connection & query execution layer
  reports.py            # Report functions wrapping SQL files with dynamic filtering
  app.py                # Main Streamlit application file (Overview page)
  /pages
    1_Performance.py    # Employee ratings & manager span of control
    2_Attrition.py      # Resignations & attrition rates over time
    3_Attendance_&_Workload.py  # Attendance correlations & over-allocated staff
    4_Salary.py         # Salaries growth trends & budget utilization
    5_Departments.py    # Department headcounts & locations breakdown
/docs
  er_diagram.md         # ER Diagram in Mermaid markdown format
  schema_design.md      # Documentation of 3NF normalization & design choices
.env.example            # Environment variables template
.gitignore              # Standard Git ignore rules
requirements.txt        # Pinned project dependencies
LICENSE                 # MIT License
README.md               # Setup instructions & report explanations
```

---

## Database ER Diagram

Below is the conceptual entity-relationship mapping for the HR data. (You can view the detailed schema documentation in [docs/schema_design.md](file:///docs/schema_design.md) and [docs/er_diagram.md](file:///docs/er_diagram.md)).

```mermaid
erDiagram
    DEPARTMENTS ||--o{ EMPLOYEES : "has"
    DEPARTMENTS ||--o{ PROJECTS : "funds"
    EMPLOYEES ||--o{ EMPLOYEES : "reports to"
    EMPLOYEES ||--o{ PERFORMANCE_REVIEWS : "receives"
    EMPLOYEES ||--o{ ATTENDANCE : "logs"
    EMPLOYEES ||--o{ SALARIES_HISTORY : "tracks history"
    EMPLOYEES ||--o{ EMPLOYEE_PROJECTS : "works on"
    PROJECTS ||--o{ EMPLOYEE_PROJECTS : "staffed by"
```

---

## Step-by-Step Setup Guide

Follow these instructions to run the application on your local machine:

### 1. Set Up the MySQL Database
1. Open your MySQL client (e.g. MySQL Command Line Client, Workbench, etc.) and create a new database:
   ```sql
   CREATE DATABASE employee_analytics;
   ```

### 2. Configure Environment Variables
1. Duplicate `.env.example` in the root directory and rename it to `.env`:
   ```bash
   copy .env.example .env
   ```
2. Open the `.env` file and insert your MySQL host, user, and password:
   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=employee_analytics
   ```

### 3. Initialize Python Environment & Dependencies
1. Navigate to the project folder and activate your virtual environment:
   - On Windows PowerShell:
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - On Windows Command Prompt:
     ```cmd
     .\venv\Scripts\activate.bat
     ```
2. Install the required libraries:
   ```bash
   pip install -r requirements.txt
   ```

### 4. Create Tables & Seed Data
Run the seeding script. It will read `database/schema.sql` to construct the tables, then generate and insert approximately 180 employees, 8 months of daily attendance logs (~31k records), performance history, salary timelines, and project allocations:
```bash
python database/seed_data.py
```

### 5. Launch the Streamlit Dashboard
Start the dashboard application:
```bash
streamlit run src/app.py
```
This will automatically launch `http://localhost:8501` in your default web browser.

---

## Detailed Explanation of the 10 SQL Reports

All SQL files reside in `/sql/reports/` and contain extensive comments explaining joins and aggregations.

1. **Department Summary (`01_department_summary.sql`)**
   - **What it does**: Computes current headcount, average salary, and average rating per department.
   - **Technical Details**: Uses a subquery to aggregate employee ratings before joining to prevent "fan-out" (preventing multiple reviews from multiplying employee rows and skewing salary averages).

2. **Top 10 Performers (`02_top_performers.sql`)**
   - **What it does**: Identifies the top 10 employees by average rating over the last year.
   - **Technical Details**: Joins employee, department, manager (self-join), and review tables. Utilizes a subquery to calculate a relative "last year" date from the maximum review date in the database.

3. **Attrition Analysis (`03_attrition_analysis.sql`)**
   - **What it does**: Calculates the monthly resignation count and attrition rate % per department over the last 2 years.
   - **Technical Details**: Uses recursive CTEs to generate a calendar timeline and running totals via `SUM(...) OVER (...)` window functions to track active monthly headcount.

4. **Manager Span-of-Control (`04_manager_span.sql`)**
   - **What it does**: Lists each active manager, their direct reports count, and their team's average performance rating.
   - **Technical Details**: Self-joins the `employees` table on `manager_id = employee_id` and aggregates ratings.

5. **Salary Growth Trend (`05_salary_growth.sql`)**
   - **What it does**: Compares current salary vs. salary 1 year ago, calculating the absolute change and growth %.
   - **Technical Details**: Utilizes the `LAG()` window function over partitions of `employee_id` in the `salaries_history` table, ordered by `effective_date`.

6. **Attendance vs. Performance Correlation (`06_attendance_performance.sql`)**
   - **What it does**: Compares average attendance rate against average rating per employee and flags anomalies.
   - **Technical Details**: Pre-aggregates attendance and reviews in separate CTEs to avoid join fan-out, then applies a `HAVING` clause to filter for outlier patterns.

7. **Project Workload Report (`07_project_workload.sql`)**
   - **What it does**: Calculates total weekly hours allocated to each employee on active projects, flagging over-allocated staff.
   - **Technical Details**: Joins the many-to-many relationship tables, filters on active project status, and filters for hours > 40 using a `HAVING` clause.

8. **Department Budget Utilization (`08_budget_utilization.sql`)**
   - **What it does**: Compares department budget against actual salary expenditure, calculating remaining budget and % utilization.
   - **Technical Details**: Groups active employee salaries by department and calculates ratios against department budget allocations.

9. **YoY Headcount Growth (`09_yoy_growth.sql`)**
   - **What it does**: Computes company-wide active headcount growth and rating trends year-over-year.
   - **Technical Details**: Uses `LAG()` window functions over yearly aggregates of hires and exits.

10. **Rating Distribution (`10_rating_distribution.sql`)**
    - **What it does**: Aggregates the count of reviews in each rating bucket (1-5) per department.
    - **Technical Details**: Grouped by department name and rating; structures the data specifically for stacked bar charts.
