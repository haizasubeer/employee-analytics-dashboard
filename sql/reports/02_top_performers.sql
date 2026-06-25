-- Report 2: Top 10 performers by average rating over the last year.
--
-- RATIONALE:
-- We join `employees` (e) with `departments` (d) to get their department name, 
-- and self-join `employees` as `m` to retrieve their manager's first and last name.
-- We join with `performance_reviews` (r) to calculate their average performance rating.
--
-- A subquery is used in the WHERE clause to dynamically compute the date threshold for "the last year" 
-- relative to the maximum review date present in the database. This ensures the query works 
-- even if the database is seeded with historical data.
-- We group by employee details, order by their average rating descending, and limit the results to 10.

SELECT 
    e.employee_id,
    e.first_name || ' ' || e.last_name AS employee_name,
    e.job_title,
    d.department_name,
    m.first_name || ' ' || m.last_name AS manager_name,
    ROUND(AVG(r.rating), 2) AS average_rating,
    ROUND(AVG(r.goals_met_pct), 2) AS average_goals_met_pct,
    COUNT(r.review_id) AS reviews_count
FROM 
    employees e
INNER JOIN 
    departments d ON e.department_id = d.department_id
LEFT JOIN 
    employees m ON e.manager_id = m.employee_id
INNER JOIN 
    performance_reviews r ON e.employee_id = r.employee_id
WHERE 
    r.review_date >= (
        -- Subquery to dynamically get the date 1 year prior to the latest review date
        SELECT date(MAX(review_date), '-1 year') 
        FROM performance_reviews
    )
GROUP BY 
    e.employee_id, 
    e.first_name, 
    e.last_name, 
    e.job_title, 
    d.department_name, 
    m.first_name, 
    m.last_name
ORDER BY 
    average_rating DESC, 
    average_goals_met_pct DESC
LIMIT 10;
