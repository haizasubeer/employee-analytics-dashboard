-- Report 8: Department Budget Utilization
--
-- RATIONALE:
-- This report compares each department's allocated budget against its actual total annual salary spend 
-- for current active employees.
--
-- We join the `departments` (d) table with the `employees` (e) table (filtered for 'active' status).
-- We group by department, calculating the sum of active employee salaries.
-- Then, we compute the budget utilization percentage as:
-- (Total Salary Spend / Department Budget) * 100.
-- We also flag departments that are over-budget (utilization > 100%).

SELECT 
    d.department_id,
    d.department_name,
    d.location,
    d.budget AS department_budget,
    COUNT(e.employee_id) AS active_headcount,
    COALESCE(SUM(e.salary), 0.00) AS total_salary_spend,
    ROUND(d.budget - COALESCE(SUM(e.salary), 0.00), 2) AS remaining_budget,
    ROUND((COALESCE(SUM(e.salary), 0.00) / d.budget) * 100, 2) AS utilization_pct,
    CASE 
        WHEN COALESCE(SUM(e.salary), 0.00) > d.budget THEN 'OVER-BUDGET'
        WHEN COALESCE(SUM(e.salary), 0.00) >= d.budget * 0.90 THEN 'NEAR BUDGET LIMIT'
        ELSE 'WITHIN BUDGET'
    END AS budget_status
FROM 
    departments d
LEFT JOIN 
    employees e ON d.department_id = e.department_id AND e.employment_status = 'active'
GROUP BY 
    d.department_id, 
    d.department_name, 
    d.location, 
    d.budget
ORDER BY 
    utilization_pct DESC;
