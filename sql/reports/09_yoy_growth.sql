-- Report 9: Year-over-Year Company-wide Headcount Growth and Average Rating Trend
--
-- RATIONALE:
-- This report calculates the company-wide headcount and average performance rating trend for each calendar year.
--
-- We use a CTE `yearly_activity` to count the number of hires and exits (using their last attendance date) 
-- for each calendar year from 2021 to 2026.
-- We also calculate the average performance rating of reviews conducted in each calendar year.
--
-- Then we use a running sum (window function) to compute the active headcount at the end of each year:
-- Running Hires - Running Exits.
--
-- Finally, we use the `LAG()` window function to retrieve the previous year's active headcount and 
-- average rating, enabling the calculation of:
-- 1. Headcount Growth (absolute and percentage change).
-- 2. Performance Rating change (difference).

WITH RECURSIVE year_calendar AS (
    SELECT 2021 AS cal_year
    UNION ALL
    SELECT cal_year + 1
    FROM year_calendar
    WHERE cal_year < 2026
),
employee_lifecycle AS (
    SELECT 
        e.employee_id,
        CAST(strftime('%Y', e.hire_date) AS INTEGER) AS hire_year,
        CASE 
            WHEN e.employment_status IN ('resigned', 'terminated') THEN 
                CAST(strftime('%Y', (SELECT MAX(date) FROM attendance a WHERE a.employee_id = e.employee_id)) AS INTEGER)
            ELSE NULL 
        END AS exit_year
    FROM 
        employees e
),
yearly_hires_exits AS (
    SELECT 
        yc.cal_year,
        COUNT(CASE WHEN el.hire_year = yc.cal_year THEN 1 END) AS hires_count,
        COUNT(CASE WHEN el.exit_year = yc.cal_year THEN 1 END) AS exits_count
    FROM 
        year_calendar yc
    LEFT JOIN 
        employee_lifecycle el ON el.hire_year = yc.cal_year OR el.exit_year = yc.cal_year
    GROUP BY 
        yc.cal_year
),
yearly_ratings AS (
    SELECT 
        CAST(strftime('%Y', review_date) AS INTEGER) AS cal_year,
        AVG(rating) AS avg_rating
    FROM 
        performance_reviews
    GROUP BY 
        CAST(strftime('%Y', review_date) AS INTEGER)
),
headcount_aggregation AS (
    SELECT 
        yhe.cal_year,
        -- Running sum of hires minus exits to find active headcount at year end
        SUM(yhe.hires_count - yhe.exits_count) OVER (ORDER BY yhe.cal_year) AS active_headcount,
        ROUND(COALESCE(yr.avg_rating, 0.00), 2) AS average_performance_rating
    FROM 
        yearly_hires_exits yhe
    LEFT JOIN 
        yearly_ratings yr ON yhe.cal_year = yr.cal_year
)
SELECT 
    ha.cal_year AS year,
    ha.active_headcount,
    -- Headcount growth metrics using LAG()
    LAG(ha.active_headcount, 1) OVER (ORDER BY ha.cal_year) AS previous_year_headcount,
    ha.active_headcount - LAG(ha.active_headcount, 1) OVER (ORDER BY ha.cal_year) AS headcount_growth_absolute,
    ROUND(
        ((ha.active_headcount - LAG(ha.active_headcount, 1) OVER (ORDER BY ha.cal_year)) / 
        NULLIF(LAG(ha.active_headcount, 1) OVER (ORDER BY ha.cal_year), 0)) * 100, 2
    ) AS headcount_growth_pct,
    -- Performance trend metrics using LAG()
    ha.average_performance_rating,
    LAG(ha.average_performance_rating, 1) OVER (ORDER BY ha.cal_year) AS previous_year_rating,
    ROUND(ha.average_performance_rating - LAG(ha.average_performance_rating, 1) OVER (ORDER BY ha.cal_year), 2) AS rating_change_yoy
FROM 
    headcount_aggregation ha
ORDER BY 
    year DESC;
