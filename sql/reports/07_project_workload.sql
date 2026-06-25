-- Report 7: Project Workload Report
--
-- RATIONALE:
-- We calculate the total weekly hours allocated to each employee across all active projects.
-- 
-- We join the `employee_projects` (ep) junction table with the `projects` (p) table, 
-- filtering only for projects with an 'active' status.
-- We join with the `employees` (e) and `departments` (d) tables to retrieve identifying information.
--
-- We group by employee details and sum their weekly allocated hours.
-- Using a HAVING clause, we flag and filter for employees who are over-allocated, 
-- defined as having a total weekly allocation of strictly more than 40 hours.

SELECT 
    e.employee_id,
    e.first_name || ' ' || e.last_name AS employee_name,
    e.job_title,
    d.department_name,
    COUNT(ep.project_id) AS active_projects_count,
    SUM(ep.hours_allocated) AS total_hours_allocated,
    -- Simple indicator flag
    CASE 
        WHEN SUM(ep.hours_allocated) > 40.00 THEN 'OVER-ALLOCATED'
        ELSE 'NORMAL'
    END AS workload_status
FROM 
    employees e
INNER JOIN 
    departments d ON e.department_id = d.department_id
INNER JOIN 
    employee_projects ep ON e.employee_id = ep.employee_id
INNER JOIN 
    projects p ON ep.project_id = p.project_id
WHERE 
    p.status = 'active'
    AND e.employment_status = 'active'
GROUP BY 
    e.employee_id, 
    e.first_name, 
    e.last_name, 
    e.job_title, 
    d.department_name
HAVING 
    total_hours_allocated > 40.00
ORDER BY 
    total_hours_allocated DESC;
