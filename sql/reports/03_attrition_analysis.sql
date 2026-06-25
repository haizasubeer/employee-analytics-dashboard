-- Report 3: Attrition Analysis (Monthly resignation count and attrition rate % per department over the last 2 years).
--
-- RATIONALE:
-- Since the `employees` table does not have an explicit `exit_date` column, we determine the exit date of 
-- resigned or terminated employees by finding their last recorded date in the `attendance` table.
-- 
-- We define a CTE `employee_tenure` to map each employee's hire date, exit date (if inactive), and department.
-- Then we generate a calendar of all months in the last 2 years.
-- We join the calendar with departments and aggregate the number of active employees and exits for each month.
-- Finally, we use a window function `SUM(...) OVER (...)` to calculate the running total of active employees
-- (headcount) per department over time, and compute the attrition rate as:
-- (Exits in Month / Active Headcount at End of Month) * 100.

WITH RECURSIVE calendar AS (
    -- Generate months for the last 24 months dynamically
    SELECT strftime('%Y-%m-01', 'now', '-24 months') AS month_start
    UNION ALL
    SELECT date(month_start, '+1 month')
    FROM calendar
    WHERE month_start < strftime('%Y-%m-01', 'now')
),
employee_tenure AS (
    -- Retrieve hire date, exit date, and department for each employee
    SELECT 
        e.employee_id,
        e.department_id,
        e.hire_date,
        e.employment_status,
        CASE 
            WHEN e.employment_status IN ('resigned', 'terminated') THEN (
                SELECT MAX(date) 
                FROM attendance a 
                WHERE a.employee_id = e.employee_id
            )
            ELSE NULL 
        END AS exit_date
    FROM 
        employees e
),
dept_monthly_stats AS (
    -- Count hires and exits for each department in each month
    SELECT 
        strftime('%Y-%m', c.month_start) AS month_key,
        c.month_start,
        d.department_id,
        d.department_name,
        -- Headcount change: +1 for hires, -1 for exits
        COUNT(CASE WHEN e.hire_date BETWEEN c.month_start AND date(c.month_start, '+1 month', '-1 day') THEN 1 END) AS hires_in_month,
        COUNT(CASE WHEN e.exit_date BETWEEN c.month_start AND date(c.month_start, '+1 month', '-1 day') THEN 1 END) AS exits_in_month
    FROM 
        calendar c
    CROSS JOIN 
        departments d
    LEFT JOIN 
        employee_tenure e ON e.department_id = d.department_id
    GROUP BY 
        c.month_start, 
        d.department_id, 
        d.department_name
),
cumulative_stats AS (
    -- Use window functions to calculate the running active headcount per department
    SELECT 
        month_key,
        department_name,
        exits_in_month,
        -- Running sum of hires minus exits up to the current month
        SUM(hires_in_month - exits_in_month) OVER (
            PARTITION BY department_id 
            ORDER BY month_start
        ) AS net_change_in_period
    FROM 
        dept_monthly_stats
)
SELECT 
    c.month_key AS month,
    c.department_name,
    c.exits_in_month AS resignations_count,
    -- To calculate current active headcount, we sum the net changes up to this month
    -- We ensure headcount is at least 1 to prevent division by zero
    ROUND(
        (c.exits_in_month / NULLIF(
            (SELECT SUM(hires_in_month - exits_in_month) 
             FROM dept_monthly_stats s 
             WHERE s.department_id = d.department_id AND s.month_start <= m.month_start
            ), 0)
        ) * 100, 2
    ) AS attrition_rate_pct
FROM 
    dept_monthly_stats c
JOIN 
    departments d ON c.department_id = d.department_id
JOIN 
    calendar m ON c.month_start = m.month_start
ORDER BY 
    month DESC, 
    attrition_rate_pct DESC;
