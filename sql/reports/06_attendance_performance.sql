-- Report 6: Attendance vs. Performance Correlation
--
-- RATIONALE:
-- We calculate the average attendance percentage and average performance rating per employee.
-- 
-- To avoid the fan-out join problem (which would multiply attendance rows by performance review rows),
-- we aggregate both metrics separately in CTEs (`emp_attendance` and `emp_performance`) before joining them.
--
-- - Attendance % is calculated as: (days present/wfh) / (total recorded weekdays) * 100.
-- - Average Performance Rating is the average rating across all reviews.
--
-- An outer query joins these aggregates with employee details and uses a CASE statement to flag:
-- 1. 'Low Attendance, High Performer': Attendance < 85% but Rating >= 4.0 (highly efficient or outlier)
-- 2. 'High Attendance, Low Performer': Attendance >= 95% but Rating <= 2.5 (present but low output)
-- 3. 'Consistent': Everyone else.
--
-- We use a HAVING clause to show only flagged anomalies or all correlations based on user preference, 
-- or we can filter for anomalies in the SELECT. Here, we flag all employees and order them to bring anomalies to the top.

WITH emp_attendance AS (
    SELECT 
        employee_id,
        COUNT(attendance_id) AS total_days,
        SUM(CASE WHEN status IN ('present', 'wfh') THEN 1 ELSE 0 END) AS days_worked,
        ROUND((SUM(CASE WHEN status IN ('present', 'wfh') THEN 1 ELSE 0 END) / COUNT(attendance_id)) * 100, 2) AS attendance_pct
    FROM 
        attendance
    GROUP BY 
        employee_id
),
emp_performance AS (
    SELECT 
        employee_id,
        ROUND(AVG(rating), 2) AS average_rating
    FROM 
        performance_reviews
    GROUP BY 
        employee_id
)
SELECT 
    e.employee_id,
    e.first_name || ' ' || e.last_name AS employee_name,
    e.job_title,
    d.department_name,
    att.attendance_pct,
    perf.average_rating,
    CASE 
        WHEN att.attendance_pct < 85.00 AND perf.average_rating >= 4.00 THEN 'Low Attendance, High Performer'
        WHEN att.attendance_pct >= 95.00 AND perf.average_rating <= 2.50 THEN 'High Attendance, Low Performer'
        ELSE 'Consistent'
    END AS correlation_flag
FROM 
    employees e
INNER JOIN 
    departments d ON e.department_id = d.department_id
INNER JOIN 
    emp_attendance att ON e.employee_id = att.employee_id
INNER JOIN 
    emp_performance perf ON e.employee_id = perf.employee_id
GROUP BY 
    e.employee_id, 
    e.first_name, 
    e.last_name, 
    e.job_title, 
    d.department_name, 
    att.attendance_pct, 
    perf.average_rating
HAVING 
    correlation_flag IN ('Low Attendance, High Performer', 'High Attendance, Low Performer')
ORDER BY 
    correlation_flag, 
    average_rating DESC;
