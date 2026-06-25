-- Report 5: Salary Growth Trend per Employee
--
-- RATIONALE:
-- We use the `salaries_history` table to track changes in compensation.
-- Using the window function `LAG(salary, 1) OVER (PARTITION BY employee_id ORDER BY effective_date)`, 
-- we retrieve the employee's previous salary (which, with annual salary reviews, corresponds to the salary 1 year ago).
--
-- We assign a rank to each salary record using `ROW_NUMBER() OVER (PARTITION BY employee_id ORDER BY effective_date DESC)`
-- so we can easily filter for the employee's most recent salary record (where row_num = 1).
--
-- We join with the `employees` and `departments` tables to include the employee's full name, department, 
-- and job title for the final report.

WITH ranked_salaries AS (
    SELECT 
        employee_id,
        effective_date,
        salary AS current_salary,
        -- Get the previous salary in the chronological sequence
        LAG(salary, 1) OVER (PARTITION BY employee_id ORDER BY effective_date) AS previous_salary,
        -- Get the reason for the change
        change_reason,
        -- Rank from newest to oldest to find the current salary record
        ROW_NUMBER() OVER (PARTITION BY employee_id ORDER BY effective_date DESC) AS rn
    FROM 
        salaries_history
)
SELECT 
    e.employee_id,
    e.first_name || ' ' || e.last_name AS employee_name,
    e.job_title,
    d.department_name,
    rs.effective_date AS last_promotion_date,
    rs.current_salary,
    rs.previous_salary AS salary_one_year_ago,
    -- Calculate difference and % change
    ROUND(rs.current_salary - rs.previous_salary, 2) AS salary_increase,
    ROUND(((rs.current_salary - rs.previous_salary) / rs.previous_salary) * 100, 2) AS growth_percentage,
    rs.change_reason
FROM 
    ranked_salaries rs
INNER JOIN 
    employees e ON rs.employee_id = e.employee_id
INNER JOIN 
    departments d ON e.department_id = d.department_id
WHERE 
    rs.rn = 1 -- Only the most recent salary change record
    AND rs.previous_salary IS NOT NULL -- Exclude employees who have only had one salary tier (no history of changes)
ORDER BY 
    growth_percentage DESC;
