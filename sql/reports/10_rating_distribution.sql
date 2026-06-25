-- Report 10: Rating Distribution per Department
--
-- RATIONALE:
-- This query counts the number of performance review ratings in each bucket (1 to 5) for each department.
-- It joins the `performance_reviews` (r) table with `employees` (e) and `departments` (d).
--
-- The result is grouped by department name and rating value.
-- This data structure is ideal for generating a stacked bar chart in Streamlit (e.g., departments on the X-axis,
-- count on the Y-axis, and rating buckets stacked as colors).

SELECT 
    d.department_id,
    d.department_name,
    r.rating,
    COUNT(r.review_id) AS review_count
FROM 
    performance_reviews r
INNER JOIN 
    employees e ON r.employee_id = e.employee_id
INNER JOIN 
    departments d ON e.department_id = d.department_id
GROUP BY 
    d.department_id, 
    d.department_name, 
    r.rating
ORDER BY 
    d.department_name, 
    r.rating;
