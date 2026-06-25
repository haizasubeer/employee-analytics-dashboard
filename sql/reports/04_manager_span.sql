-- Report 4: Manager Span-of-Control Report
--
-- RATIONALE:
-- This query performs a self-join on the `employees` table:
-- - `m` represents the managers.
-- - `e` represents the direct reports.
-- We join with `departments` to show where each manager belongs.
-- We join `e` with `performance_reviews` (r) to calculate the average performance rating of the manager's team.
-- We filter for active employees to reflect current manager workloads and team performance.
-- Grouping by the manager's details, we COUNT(e.employee_id) for the span-of-control headcount 
-- and AVG(r.rating) for the average team score.

SELECT 
    m.employee_id AS manager_id,
    m.first_name || ' ' || m.last_name AS manager_name,
    m.job_title AS manager_title,
    d.department_name AS manager_department,
    COUNT(DISTINCT e.employee_id) AS direct_reports_count,
    ROUND(AVG(pr.avg_rating), 2) AS average_team_rating
FROM 
    employees m
INNER JOIN 
    employees e ON m.employee_id = e.manager_id
INNER JOIN 
    departments d ON m.department_id = d.department_id
LEFT JOIN (
    -- Subquery to pre-aggregate average rating per direct report
    SELECT 
        employee_id, 
        AVG(rating) AS avg_rating
    FROM 
        performance_reviews
    GROUP BY 
        employee_id
) pr ON e.employee_id = pr.employee_id
WHERE 
    m.employment_status = 'active'
    AND e.employment_status = 'active'
GROUP BY 
    m.employee_id, 
    m.first_name, 
    m.last_name, 
    m.job_title, 
    d.department_name
ORDER BY 
    direct_reports_count DESC, 
    average_team_rating DESC;
