-- Report 1: Department-wise headcount, average salary, and average performance rating.
-- 
-- RATIONALE:
-- We join the `departments` table with the `employees` table to get the headcount and salaries.
-- To include the average performance rating, we left-join a subquery that calculates the average 
-- rating per employee first. Joining `performance_reviews` directly would create a "fan-out" effect 
-- (multiplying employee rows by their number of reviews), which would skew the COUNT(employee_id) 
-- and AVG(salary) calculations.
--
-- We filter for 'active' employees to represent the current state of the departments.

SELECT 
    d.department_id,
    d.department_name,
    d.location,
    COUNT(e.employee_id) AS headcount,
    ROUND(AVG(e.salary), 2) AS average_salary,
    ROUND(AVG(emp_perf.avg_rating), 2) AS average_performance_rating
FROM 
    departments d
LEFT JOIN 
    employees e ON d.department_id = e.department_id AND e.employment_status = 'active'
LEFT JOIN (
    -- Subquery to calculate the average rating per employee to prevent fan-out skew
    SELECT 
        employee_id, 
        AVG(rating) AS avg_rating
    FROM 
        performance_reviews
    GROUP BY 
        employee_id
) emp_perf ON e.employee_id = emp_perf.employee_id
GROUP BY 
    d.department_id, 
    d.department_name, 
    d.location
ORDER BY 
    headcount DESC;
