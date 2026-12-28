-- Workforce Intelligence Project
-- 1. Workforce headcount overview

SELECT
    COUNT(*) AS total_employees,

    COUNT(*) FILTER (
        WHERE employment_status = 'Active'
    ) AS active_employees,

    COUNT(*) FILTER (
        WHERE employment_status = 'Inactive'
    ) AS inactive_employees,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE employment_status = 'Active'
        ) / NULLIF(COUNT(*), 0), 2
    ) AS active_employee_percentage

FROM workforce.employees;

-- 2. Departmental workforce analysis

SELECT
    d.department_name,

    COUNT(e.employee_id) AS total_employees,

    COUNT(e.employee_id) FILTER (
        WHERE e.employment_status = 'Active'
    ) AS active_employees,

    COUNT(e.employee_id) FILTER (
        WHERE e.employment_status = 'Inactive'
    ) AS inactive_employees,

    ROUND(
        100.0 * COUNT(e.employee_id) FILTER (
            WHERE e.employment_status = 'Active'
        ) / NULLIF(COUNT(e.employee_id), 0), 2
    ) AS active_percentage

FROM workforce.departments d

LEFT JOIN workforce.employees e
    ON d.department_id = e.department_id

GROUP BY d.department_id, d.department_name

ORDER BY active_employees DESC;

-- 3. Overall payroll expenditure analysis

SELECT
    COUNT(*) AS total_payroll_records,

    COUNT(DISTINCT employee_id)
        AS employees_paid,

    ROUND(SUM(basic_salary), 2)
        AS total_basic_salary,

    ROUND(SUM(overtime_pay), 2)
        AS total_overtime_pay,

    ROUND(SUM(deductions), 2)
        AS total_deductions,

    ROUND(SUM(basic_salary + overtime_pay), 2)
        AS total_gross_pay,

    ROUND(
        SUM(basic_salary + overtime_pay - deductions), 2
    ) AS total_net_pay,

    ROUND(
        AVG(basic_salary + overtime_pay - deductions), 2
    ) AS average_monthly_net_pay

FROM workforce.payroll;

-- 4. Payroll expenditure by department

SELECT
    d.department_name,

    COUNT(DISTINCT p.employee_id)
        AS employees_paid,

    ROUND(SUM(p.basic_salary), 2)
        AS total_basic_salary,

    ROUND(SUM(p.overtime_pay), 2)
        AS total_overtime_pay,

    ROUND(
        SUM(p.basic_salary + p.overtime_pay), 2
    ) AS total_gross_pay,

    ROUND(
        SUM(p.basic_salary + p.overtime_pay
            - p.deductions), 2
    ) AS total_net_pay,

    ROUND(
        100.0 * SUM(p.overtime_pay) /
        NULLIF(
            SUM(p.basic_salary + p.overtime_pay), 0
        ), 2
    ) AS overtime_percentage

FROM workforce.payroll p

INNER JOIN workforce.employees e
    ON p.employee_id = e.employee_id

INNER JOIN workforce.departments d
    ON e.department_id = d.department_id

GROUP BY d.department_id, d.department_name

ORDER BY total_gross_pay DESC;

-- 4. Payroll expenditure by department

SELECT
    d.department_name,

    COUNT(DISTINCT p.employee_id)
        AS employees_paid,

    ROUND(SUM(p.basic_salary), 2)
        AS total_basic_salary,

    ROUND(SUM(p.overtime_pay), 2)
        AS total_overtime_pay,

    ROUND(
        SUM(p.basic_salary + p.overtime_pay), 2
    ) AS total_gross_pay,

    ROUND(
        SUM(p.basic_salary + p.overtime_pay
            - p.deductions), 2
    ) AS total_net_pay,

    ROUND(
        100.0 * SUM(p.overtime_pay) /
        NULLIF(
            SUM(p.basic_salary + p.overtime_pay), 0
        ), 2
    ) AS overtime_percentage

FROM workforce.payroll p

INNER JOIN workforce.employees e
    ON p.employee_id = e.employee_id

INNER JOIN workforce.departments d
    ON e.department_id = d.department_id

GROUP BY d.department_id, d.department_name

ORDER BY total_gross_pay DESC;

-- 5. Monthly payroll expenditure trends

SELECT
    DATE_TRUNC('month', pay_date)::DATE
        AS payroll_month,

    COUNT(DISTINCT employee_id)
        AS employees_paid,

    ROUND(SUM(basic_salary), 2)
        AS total_basic_salary,

    ROUND(SUM(overtime_pay), 2)
        AS total_overtime_pay,

    ROUND(SUM(deductions), 2)
        AS total_deductions,

    ROUND(
        SUM(basic_salary + overtime_pay), 2
    ) AS total_gross_pay,

    ROUND(
        SUM(basic_salary + overtime_pay
            - deductions), 2
    ) AS total_net_pay,

    ROUND(
        100.0 * SUM(overtime_pay) /
        NULLIF(
            SUM(basic_salary + overtime_pay), 0
        ), 2
    ) AS overtime_percentage

FROM workforce.payroll

GROUP BY DATE_TRUNC('month', pay_date)

ORDER BY payroll_month;

-- 6. Month-on-month payroll expenditure analysis

WITH monthly_payroll AS (

    SELECT
        DATE_TRUNC('month', pay_date)::DATE
            AS payroll_month,

        COUNT(DISTINCT employee_id)
            AS employees_paid,

        SUM(basic_salary + overtime_pay)
            AS total_gross_pay

    FROM workforce.payroll

    GROUP BY DATE_TRUNC('month', pay_date)

),

payroll_comparison AS (

    SELECT
        payroll_month,
        employees_paid,
        total_gross_pay,

        LAG(total_gross_pay) OVER (
            ORDER BY payroll_month
        ) AS previous_month_pay

    FROM monthly_payroll

)

SELECT
    payroll_month,
    employees_paid,

    ROUND(total_gross_pay, 2)
        AS current_month_pay,

    ROUND(previous_month_pay, 2)
        AS previous_month_pay,

    ROUND(
        total_gross_pay - previous_month_pay, 2
    ) AS monthly_change,

    ROUND(
        100.0 *
        (total_gross_pay - previous_month_pay)
        / NULLIF(previous_month_pay, 0), 2
    ) AS monthly_change_percentage

FROM payroll_comparison
ORDER BY payroll_month;

-- 7. Cumulative payroll expenditure analysis

WITH monthly_payroll AS (

    SELECT
        DATE_TRUNC('month', pay_date)::DATE
            AS payroll_month,

        SUM(basic_salary + overtime_pay)
            AS total_gross_pay,

        SUM(overtime_pay)
            AS total_overtime_pay

    FROM workforce.payroll

    GROUP BY DATE_TRUNC('month', pay_date)

)

SELECT
    payroll_month,

    ROUND(total_gross_pay, 2)
        AS monthly_gross_pay,

    ROUND(
        SUM(total_gross_pay) OVER (
            ORDER BY payroll_month
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ), 2
    ) AS cumulative_gross_pay,

    ROUND(total_overtime_pay, 2)
        AS monthly_overtime_pay,

    ROUND(
        SUM(total_overtime_pay) OVER (
            ORDER BY payroll_month
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ), 2
    ) AS cumulative_overtime_pay

FROM monthly_payroll

ORDER BY payroll_month;

-- 7. Cumulative payroll expenditure analysis

WITH monthly_payroll AS (

    SELECT
        DATE_TRUNC('month', pay_date)::DATE
            AS payroll_month,

        SUM(basic_salary + overtime_pay)
            AS total_gross_pay,

        SUM(overtime_pay)
            AS total_overtime_pay

    FROM workforce.payroll

    GROUP BY DATE_TRUNC('month', pay_date)

)

SELECT
    payroll_month,

    ROUND(total_gross_pay, 2)
        AS monthly_gross_pay,

    ROUND(
        SUM(total_gross_pay) OVER (
            ORDER BY payroll_month
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ), 2
    ) AS cumulative_gross_pay,

    ROUND(total_overtime_pay, 2)
        AS monthly_overtime_pay,

    ROUND(
        SUM(total_overtime_pay) OVER (
            ORDER BY payroll_month
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ), 2
    ) AS cumulative_overtime_pay

FROM monthly_payroll
ORDER BY payroll_month;

-- 8. Departmental payroll expenditure ranking

WITH departmental_payroll AS (

    SELECT
        d.department_name,

        COUNT(DISTINCT p.employee_id)
            AS employees_paid,

        SUM(p.basic_salary + p.overtime_pay)
            AS total_gross_pay,

        SUM(p.overtime_pay)
            AS total_overtime_pay

    FROM workforce.payroll p

    INNER JOIN workforce.employees e
        ON p.employee_id = e.employee_id

    INNER JOIN workforce.departments d
        ON e.department_id = d.department_id

    GROUP BY d.department_id, d.department_name

)

SELECT
    department_name,
    employees_paid,

    ROUND(total_gross_pay, 2)
        AS total_gross_pay,

    ROUND(total_overtime_pay, 2)
        AS total_overtime_pay,

    ROUND(
        100.0 * total_overtime_pay
        / NULLIF(total_gross_pay, 0), 2
    ) AS overtime_percentage,

    RANK() OVER (
        ORDER BY total_gross_pay DESC
    ) AS payroll_rank,

    DENSE_RANK() OVER (
        ORDER BY
            total_overtime_pay
            / NULLIF(total_gross_pay, 0) DESC
            NULLS LAST
    ) AS overtime_rank

FROM departmental_payroll

ORDER BY payroll_rank;

-- 9. Overall absence summary

WITH absence_calculation AS (
    SELECT
        employee_id,
        absence_type,
        absence_start_date,
        absence_end_date,
        (absence_end_date - absence_start_date + 1)
            AS absence_days
    FROM workforce.absence
)

SELECT
    COUNT(*) AS total_absence_records,

    COUNT(DISTINCT employee_id)
        AS employees_with_absence,

    SUM(absence_days)
        AS total_absence_days,

    ROUND(AVG(absence_days), 2)
        AS average_absence_duration,

    COUNT(*) FILTER (
        WHERE absence_type = 'Sickness'
    ) AS sickness_records,

    SUM(absence_days) FILTER (
        WHERE absence_type = 'Sickness'
    ) AS total_sickness_days,

    ROUND(
        AVG(absence_days) FILTER (
            WHERE absence_type = 'Sickness'
        ), 2
    ) AS average_sickness_duration

FROM absence_calculation;

-- 9.2 Absence analysis by category

WITH absence_calculation AS (
    SELECT
        employee_id,
        absence_type,
        (absence_end_date - absence_start_date + 1)
            AS absence_days
    FROM workforce.absence
)

SELECT
    absence_type,

    COUNT(*) AS absence_records,

    COUNT(DISTINCT employee_id)
        AS affected_employees,

    SUM(absence_days)
        AS total_absence_days,

    ROUND(AVG(absence_days), 2)
        AS average_absence_duration,

    ROUND(
        100.0 * SUM(absence_days)
        / NULLIF(SUM(SUM(absence_days)) OVER (), 0),
        2
    ) AS absence_percentage

FROM absence_calculation

GROUP BY absence_type

ORDER BY total_absence_days DESC;

-- 9.3 Departmental absence and sickness analysis

WITH absence_calculation AS (
    SELECT
        employee_id,
        absence_type,
        (absence_end_date - absence_start_date + 1)
            AS absence_days
    FROM workforce.absence
)

SELECT
    d.department_name,

    COUNT(DISTINCT e.employee_id)
        AS total_employees,

    COUNT(DISTINCT a.employee_id)
        AS employees_with_absence,

    COUNT(a.employee_id)
        AS absence_records,

    COALESCE(SUM(a.absence_days), 0)
        AS total_absence_days,

    COUNT(a.employee_id) FILTER (
        WHERE a.absence_type = 'Sickness'
    ) AS sickness_records,

    COALESCE(
        SUM(a.absence_days) FILTER (
            WHERE a.absence_type = 'Sickness'
        ), 0
    ) AS total_sickness_days,

    ROUND(
        AVG(a.absence_days), 2
    ) AS average_absence_duration,

    ROUND(
        COALESCE(SUM(a.absence_days), 0)::numeric
        / NULLIF(COUNT(DISTINCT e.employee_id), 0),
        2
    ) AS absence_days_per_employee

FROM workforce.departments d

LEFT JOIN workforce.employees e
    ON d.department_id = e.department_id

LEFT JOIN absence_calculation a
    ON e.employee_id = a.employee_id

GROUP BY
    d.department_id,
    d.department_name

ORDER BY total_absence_days DESC;

-- 9.4 Monthly absence and sickness trends

WITH daily_absence AS (
    SELECT
        a.absence_id,
        a.employee_id,
        a.absence_type,

        GENERATE_SERIES(
            a.absence_start_date::timestamp,
            a.absence_end_date::timestamp,
            INTERVAL '1 day'
        )::date AS absence_date

    FROM workforce.absence a
)

SELECT
    DATE_TRUNC('month', absence_date)::date
        AS absence_month,

    COUNT(DISTINCT absence_id)
        AS absence_records,

    COUNT(DISTINCT employee_id)
        AS employees_with_absence,

    COUNT(*)
        AS total_absence_days,

    COUNT(DISTINCT absence_id) FILTER (
        WHERE absence_type = 'Sickness'
    ) AS sickness_records,

    COUNT(*) FILTER (
        WHERE absence_type = 'Sickness'
    ) AS total_sickness_days,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE absence_type = 'Sickness'
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS sickness_percentage

FROM daily_absence

GROUP BY DATE_TRUNC('month', absence_date)

ORDER BY absence_month;

-- 9.5 Employee-level sickness and frequent absence analysis

WITH employee_sickness AS (
    SELECT
        employee_id,

        COUNT(DISTINCT absence_id)
            AS sickness_episodes,

        SUM(
            absence_end_date - absence_start_date + 1
        ) AS total_sickness_days,

        ROUND(
            AVG(
                absence_end_date - absence_start_date + 1
            ), 2
        ) AS average_sickness_duration

    FROM workforce.absence

    WHERE absence_type = 'Sickness'

    GROUP BY employee_id
)

SELECT
    e.employee_id,
    e.first_name,
    e.last_name,
    d.department_name,
    e.employment_status,

    s.sickness_episodes,
    s.total_sickness_days,
    s.average_sickness_duration,

    s.sickness_episodes *
    s.sickness_episodes *
    s.total_sickness_days
        AS bradford_factor,

    DENSE_RANK() OVER (
        ORDER BY
            s.sickness_episodes *
            s.sickness_episodes *
            s.total_sickness_days DESC
    ) AS bradford_rank

FROM employee_sickness s

INNER JOIN workforce.employees e
    ON s.employee_id = e.employee_id

INNER JOIN workforce.departments d
    ON e.department_id = d.department_id

ORDER BY bradford_factor DESC, e.employee_id

LIMIT 20;

-- 9.6 Employee turnover and retention analysis

WITH workforce_summary AS (
    SELECT
        COUNT(DISTINCT e.employee_id) FILTER (
            WHERE e.hire_date < DATE '2025-01-01'
            AND (
                x.exit_date IS NULL
                OR x.exit_date >= DATE '2025-01-01'
            )
        ) AS opening_headcount,

        COUNT(DISTINCT e.employee_id) FILTER (
            WHERE e.hire_date <= DATE '2025-12-31'
            AND (
                x.exit_date IS NULL
                OR x.exit_date > DATE '2025-12-31'
            )
        ) AS closing_headcount,

        COUNT(DISTINCT e.employee_id) FILTER (
            WHERE e.hire_date >= DATE '2025-01-01'
            AND e.hire_date < DATE '2026-01-01'
        ) AS new_hires,

        COUNT(DISTINCT x.employee_id) FILTER (
            WHERE x.exit_date >= DATE '2025-01-01'
            AND x.exit_date < DATE '2026-01-01'
        ) AS total_leavers,

        COUNT(DISTINCT e.employee_id) FILTER (
            WHERE e.hire_date < DATE '2025-01-01'
            AND (
                x.exit_date IS NULL
                OR x.exit_date > DATE '2025-12-31'
            )
        ) AS retained_employees

    FROM workforce.employees e

    LEFT JOIN workforce.employee_exits x
        ON e.employee_id = x.employee_id
)

SELECT
    opening_headcount,
    closing_headcount,
    new_hires,
    total_leavers,

    ROUND(
        (opening_headcount + closing_headcount)
        / 2.0, 2
    ) AS average_headcount,

    ROUND(
        100.0 * total_leavers /
        NULLIF(
            (opening_headcount + closing_headcount)
            / 2.0, 0
        ), 2
    ) AS turnover_rate,

    retained_employees,

    ROUND(
        100.0 * retained_employees /
        NULLIF(opening_headcount, 0), 2
    ) AS retention_rate,

    closing_headcount - opening_headcount
        AS net_workforce_change

FROM workforce_summary;

-- 9.7 Departmental turnover and retention analysis

WITH departmental_workforce AS (
    SELECT
        d.department_id,
        d.department_name,

        COUNT(DISTINCT e.employee_id) FILTER (
            WHERE e.hire_date < DATE '2025-01-01'
            AND (
                x.exit_date IS NULL
                OR x.exit_date >= DATE '2025-01-01'
            )
        ) AS opening_headcount,

        COUNT(DISTINCT e.employee_id) FILTER (
            WHERE e.hire_date <= DATE '2025-12-31'
            AND (
                x.exit_date IS NULL
                OR x.exit_date > DATE '2025-12-31'
            )
        ) AS closing_headcount,

        COUNT(DISTINCT e.employee_id) FILTER (
            WHERE e.hire_date >= DATE '2025-01-01'
            AND e.hire_date < DATE '2026-01-01'
        ) AS new_hires,

        COUNT(DISTINCT x.employee_id) FILTER (
            WHERE x.exit_date >= DATE '2025-01-01'
            AND x.exit_date < DATE '2026-01-01'
        ) AS total_leavers,

        COUNT(DISTINCT e.employee_id) FILTER (
            WHERE e.hire_date < DATE '2025-01-01'
            AND (
                x.exit_date IS NULL
                OR x.exit_date > DATE '2025-12-31'
            )
        ) AS retained_employees

    FROM workforce.departments d

    LEFT JOIN workforce.employees e
        ON d.department_id = e.department_id

    LEFT JOIN workforce.employee_exits x
        ON e.employee_id = x.employee_id

    GROUP BY
        d.department_id,
        d.department_name
),

departmental_rates AS (
    SELECT
        department_name,
        opening_headcount,
        closing_headcount,
        new_hires,
        total_leavers,

        ROUND(
            (opening_headcount + closing_headcount)
            / 2.0, 2
        ) AS average_headcount,

        ROUND(
            100.0 * total_leavers /
            NULLIF(
                (opening_headcount + closing_headcount)
                / 2.0, 0
            ), 2
        ) AS turnover_rate,

        retained_employees,

        ROUND(
            100.0 * retained_employees /
            NULLIF(opening_headcount, 0), 2
        ) AS retention_rate,

        closing_headcount - opening_headcount
            AS net_workforce_change

    FROM departmental_workforce
)

SELECT
    *,

    DENSE_RANK() OVER (
        ORDER BY turnover_rate DESC NULLS LAST
    ) AS turnover_rank

FROM departmental_rates

ORDER BY turnover_rank, department_name;

-- 9.8 Employee exit reasons and attrition analysis

SELECT
    exit_reason,

    COUNT(*) AS total_leavers,

    ROUND(
        100.0 * COUNT(*) /
        NULLIF(SUM(COUNT(*)) OVER (), 0),
        2
    ) AS exit_percentage,

    DENSE_RANK() OVER (
        ORDER BY COUNT(*) DESC
    ) AS exit_reason_rank

FROM workforce.employee_exits

WHERE exit_date >= DATE '2025-01-01'
    AND exit_date < DATE '2026-01-01'

GROUP BY exit_reason

ORDER BY exit_reason_rank, exit_reason;

-- 9.9 Departmental exit reasons analysis

WITH departmental_exits AS (
    SELECT
        d.department_name,
        x.exit_reason,

        COUNT(*) AS total_leavers

    FROM workforce.employee_exits x

    INNER JOIN workforce.employees e
        ON x.employee_id = e.employee_id

    INNER JOIN workforce.departments d
        ON e.department_id = d.department_id

    WHERE x.exit_date >= DATE '2025-01-01'
        AND x.exit_date < DATE '2026-01-01'

    GROUP BY
        d.department_name,
        x.exit_reason
)

SELECT
    department_name,
    exit_reason,
    total_leavers,

    ROUND(
        100.0 * total_leavers /
        NULLIF(
            SUM(total_leavers) OVER (
                PARTITION BY department_name
            ), 0
        ), 2
    ) AS departmental_exit_percentage,

    ROUND(
        100.0 * total_leavers /
        NULLIF(
            SUM(total_leavers) OVER (), 0
        ), 2
    ) AS organisational_exit_percentage,

    DENSE_RANK() OVER (
        ORDER BY total_leavers DESC
    ) AS exit_rank

FROM departmental_exits

ORDER BY exit_rank, department_name;

-- 9.10 Monthly employee turnover and headcount trends

WITH months AS (
    SELECT
        GENERATE_SERIES(
            DATE '2025-01-01',
            DATE '2025-12-01',
            INTERVAL '1 month'
        )::DATE AS month_start
),

monthly_workforce AS (
    SELECT
        m.month_start,

        COUNT(DISTINCT e.employee_id) FILTER (
            WHERE e.hire_date < m.month_start
            AND (
                x.exit_date IS NULL
                OR x.exit_date >= m.month_start
            )
        ) AS opening_headcount,

        COUNT(DISTINCT e.employee_id) FILTER (
            WHERE e.hire_date <
                m.month_start + INTERVAL '1 month'
            AND (
                x.exit_date IS NULL
                OR x.exit_date >=
                    m.month_start + INTERVAL '1 month'
            )
        ) AS closing_headcount,

        COUNT(DISTINCT e.employee_id) FILTER (
            WHERE e.hire_date >= m.month_start
            AND e.hire_date <
                m.month_start + INTERVAL '1 month'
        ) AS new_hires,

        COUNT(DISTINCT x.employee_id) FILTER (
            WHERE x.exit_date >= m.month_start
            AND x.exit_date <
                m.month_start + INTERVAL '1 month'
        ) AS total_leavers

    FROM months m

    CROSS JOIN workforce.employees e

    LEFT JOIN workforce.employee_exits x
        ON e.employee_id = x.employee_id

    GROUP BY m.month_start
)

SELECT
    month_start,
    opening_headcount,
    closing_headcount,
    new_hires,
    total_leavers,

    ROUND(
        (opening_headcount + closing_headcount)
        / 2.0, 2
    ) AS average_headcount,

    ROUND(
        100.0 * total_leavers /
        NULLIF(
            (opening_headcount + closing_headcount)
            / 2.0, 0
        ), 2
    ) AS monthly_turnover_rate,

    closing_headcount - opening_headcount
        AS net_workforce_change

FROM monthly_workforce

ORDER BY month_start;

-- 9.11 Employee length of service and tenure analysis

WITH employee_tenure AS (
    SELECT
        e.employee_id,
        e.employment_status,
        e.hire_date,
        x.exit_date,

        ROUND(
            (
                LEAST(
                    COALESCE(
                        x.exit_date,
                        DATE '2025-12-31'
                    ),
                    DATE '2025-12-31'
                ) - e.hire_date
            ) / 365.25, 2
        ) AS tenure_years

    FROM workforce.employees e

    LEFT JOIN workforce.employee_exits x
        ON e.employee_id = x.employee_id

    WHERE e.hire_date <= DATE '2025-12-31'
),

tenure_groups AS (
    SELECT
        *,

        CASE
            WHEN tenure_years < 1
                THEN 'Less than 1 year'
            WHEN tenure_years < 3
                THEN '1-2 years'
            WHEN tenure_years < 5
                THEN '3-4 years'
            WHEN tenure_years < 10
                THEN '5-9 years'
            ELSE '10 years and above'
        END AS tenure_band,

        CASE
            WHEN tenure_years < 1 THEN 1
            WHEN tenure_years < 3 THEN 2
            WHEN tenure_years < 5 THEN 3
            WHEN tenure_years < 10 THEN 4
            ELSE 5
        END AS tenure_order

    FROM employee_tenure
)

SELECT
    tenure_band,

    COUNT(*) AS total_employees,

    COUNT(*) FILTER (
        WHERE exit_date IS NULL
        OR exit_date > DATE '2025-12-31'
    ) AS active_employees,

    COUNT(*) FILTER (
        WHERE exit_date <= DATE '2025-12-31'
    ) AS former_employees,

    ROUND(
        AVG(tenure_years), 2
    ) AS average_tenure_years,

    ROUND(
        100.0 * COUNT(*) /
        NULLIF(SUM(COUNT(*)) OVER (), 0),
        2
    ) AS workforce_percentage

FROM tenure_groups

GROUP BY tenure_band, tenure_order

ORDER BY tenure_order;

-- 9.12 Departmental employee tenure analysis

WITH employee_tenure AS (
    SELECT
        e.employee_id,
        d.department_name,
        e.hire_date,
        x.exit_date,

        (
            LEAST(
                COALESCE(
                    x.exit_date,
                    DATE '2025-12-31'
                ),
                DATE '2025-12-31'
            ) - e.hire_date
        ) / 365.25 AS tenure_years

    FROM workforce.employees e

    INNER JOIN workforce.departments d
        ON e.department_id = d.department_id

    LEFT JOIN workforce.employee_exits x
        ON e.employee_id = x.employee_id

    WHERE e.hire_date <= DATE '2025-12-31'
),

departmental_tenure AS (
    SELECT
        department_name,

        COUNT(*) AS total_employees,

        COUNT(*) FILTER (
            WHERE exit_date IS NULL
            OR exit_date > DATE '2025-12-31'
        ) AS active_employees,

        ROUND(
            AVG(tenure_years), 2
        ) AS average_tenure_years,

        ROUND(
            AVG(tenure_years) FILTER (
                WHERE exit_date IS NULL
                OR exit_date > DATE '2025-12-31'
            ), 2
        ) AS average_active_tenure,

        ROUND(
            AVG(tenure_years) FILTER (
                WHERE exit_date <= DATE '2025-12-31'
            ), 2
        ) AS average_leaver_tenure,

        COUNT(*) FILTER (
            WHERE tenure_years >= 5
            AND (
                exit_date IS NULL
                OR exit_date > DATE '2025-12-31'
            )
        ) AS experienced_active_employees

    FROM employee_tenure

    GROUP BY department_name
)

SELECT
    *,

    ROUND(
        100.0 * experienced_active_employees /
        NULLIF(active_employees, 0), 2
    ) AS experienced_workforce_percentage,

    DENSE_RANK() OVER (
        ORDER BY average_active_tenure DESC
        NULLS LAST
    ) AS tenure_rank

FROM departmental_tenure

ORDER BY tenure_rank, department_name;

-- 9.13 Employee turnover by length of service

WITH employee_tenure AS (
    SELECT
        e.employee_id,
        e.hire_date,
        x.exit_date,

        (
            LEAST(
                COALESCE(
                    x.exit_date,
                    DATE '2025-12-31'
                ),
                DATE '2025-12-31'
            ) - e.hire_date
        ) / 365.25 AS tenure_years

    FROM workforce.employees e

    LEFT JOIN workforce.employee_exits x
        ON e.employee_id = x.employee_id

    WHERE e.hire_date <= DATE '2025-12-31'
),

tenure_groups AS (
    SELECT
        *,

        CASE
            WHEN tenure_years < 1
                THEN 'Less than 1 year'
            WHEN tenure_years < 3
                THEN '1-2 years'
            WHEN tenure_years < 5
                THEN '3-4 years'
            WHEN tenure_years < 10
                THEN '5-9 years'
            ELSE '10+ years'
        END AS tenure_band,

        CASE
            WHEN tenure_years < 1 THEN 1
            WHEN tenure_years < 3 THEN 2
            WHEN tenure_years < 5 THEN 3
            WHEN tenure_years < 10 THEN 4
            ELSE 5
        END AS tenure_order

    FROM employee_tenure
),

tenure_summary AS (
    SELECT
        tenure_band,
        tenure_order,

        COUNT(*) AS total_employees,

        COUNT(*) FILTER (
            WHERE exit_date IS NULL
            OR exit_date > DATE '2025-12-31'
        ) AS active_employees,

        COUNT(*) FILTER (
            WHERE exit_date >= DATE '2025-01-01'
            AND exit_date < DATE '2026-01-01'
        ) AS total_leavers

    FROM tenure_groups

    GROUP BY tenure_band, tenure_order
)

SELECT
    tenure_band,
    total_employees,
    active_employees,
    total_leavers,

    ROUND(
        100.0 * total_leavers /
        NULLIF(total_employees, 0), 2
    ) AS leaver_percentage,

    ROUND(
        100.0 * total_leavers /
        NULLIF(SUM(total_leavers) OVER (), 0), 2
    ) AS share_of_total_exits,

    DENSE_RANK() OVER (
        ORDER BY
            100.0 * total_leavers /
            NULLIF(total_employees, 0)
            DESC NULLS LAST
    ) AS exit_risk_rank

FROM tenure_summary

ORDER BY tenure_order;

-- 9.14 Integrated workforce risk analysis

WITH employee_metrics AS (
    SELECT
        e.department_id,

        COUNT(*) AS total_employees,

        COUNT(*) FILTER (
            WHERE e.employment_status = 'Active'
        ) AS active_employees,

        COUNT(*) FILTER (
            WHERE e.employment_status = 'Active'
            AND e.hire_date <= DATE '2020-12-31'
        ) AS experienced_employees

    FROM workforce.employees e

    GROUP BY e.department_id
),

exit_metrics AS (
    SELECT
        e.department_id,

        COUNT(DISTINCT x.employee_id)
            AS total_leavers

    FROM workforce.employee_exits x

    INNER JOIN workforce.employees e
        ON x.employee_id = e.employee_id

    WHERE x.exit_date >= DATE '2025-01-01'
        AND x.exit_date < DATE '2026-01-01'

    GROUP BY e.department_id
),

payroll_metrics AS (
    SELECT
        e.department_id,

        SUM(p.basic_salary + p.overtime_pay)
            AS total_gross_pay,

        SUM(p.overtime_pay)
            AS total_overtime_pay

    FROM workforce.payroll p

    INNER JOIN workforce.employees e
        ON p.employee_id = e.employee_id

    WHERE p.pay_date >= DATE '2025-01-01'
        AND p.pay_date < DATE '2026-01-01'

    GROUP BY e.department_id
),

absence_metrics AS (
    SELECT
        e.department_id,

        COUNT(*) FILTER (
            WHERE a.absence_type = 'Sickness'
        ) AS sickness_records

    FROM workforce.absence a

    INNER JOIN workforce.employees e
        ON a.employee_id = e.employee_id

    GROUP BY e.department_id
),

integrated_metrics AS (
    SELECT
        d.department_name,

        em.total_employees,
        em.active_employees,
        em.experienced_employees,

        COALESCE(x.total_leavers, 0)
            AS total_leavers,

        COALESCE(a.sickness_records, 0)
            AS sickness_records,

        ROUND(
            100.0 * COALESCE(x.total_leavers, 0)
            / NULLIF(em.total_employees, 0),
            2
        ) AS leaver_percentage,

        ROUND(
            1.0 * COALESCE(a.sickness_records, 0)
            / NULLIF(em.total_employees, 0),
            2
        ) AS sickness_records_per_employee,

        ROUND(
            100.0 * p.total_overtime_pay
            / NULLIF(p.total_gross_pay, 0),
            2
        ) AS overtime_percentage,

        ROUND(
            100.0 * em.experienced_employees
            / NULLIF(em.active_employees, 0),
            2
        ) AS experienced_workforce_percentage

    FROM workforce.departments d

    INNER JOIN employee_metrics em
        ON d.department_id = em.department_id

    LEFT JOIN exit_metrics x
        ON d.department_id = x.department_id

    LEFT JOIN payroll_metrics p
        ON d.department_id = p.department_id

    LEFT JOIN absence_metrics a
        ON d.department_id = a.department_id
),

risk_assessment AS (
    SELECT
        *,

        CASE
            WHEN leaver_percentage >= 10
            THEN 1 ELSE 0
        END

        +

        CASE
            WHEN sickness_records_per_employee >= 0.70
            THEN 1 ELSE 0
        END

        +

        CASE
            WHEN overtime_percentage >= 7.50
            THEN 1 ELSE 0
        END

        +

        CASE
            WHEN experienced_workforce_percentage < 40
            THEN 1 ELSE 0
        END AS risk_score

    FROM integrated_metrics
)

SELECT
    *,

    CASE
        WHEN risk_score >= 3 THEN 'High Risk'
        WHEN risk_score = 2 THEN 'Medium Risk'
        ELSE 'Low Risk'
    END AS risk_category,

    DENSE_RANK() OVER (
        ORDER BY risk_score DESC
    ) AS risk_rank

FROM risk_assessment

ORDER BY
    risk_rank,
    leaver_percentage DESC,
    department_name;


-- ============================================
-- 9.15 Executive Workforce KPI Summary
-- ============================================

WITH employee_summary AS (
    SELECT
        COUNT(*) AS total_employees,

        COUNT(*) FILTER (
            WHERE employment_status = 'Active'
        ) AS active_employees

    FROM workforce.employees
),

exit_summary AS (
    SELECT
        COUNT(*) AS total_leavers

    FROM workforce.employee_exits

    WHERE exit_date >= DATE '2025-01-01'
      AND exit_date < DATE '2026-01-01'
),

payroll_summary AS (
    SELECT
        SUM(basic_salary + overtime_pay)
            AS total_gross_pay,

        SUM(overtime_pay)
            AS total_overtime_pay,

        SUM(deductions)
            AS total_deductions

    FROM workforce.payroll

    WHERE pay_date >= DATE '2025-01-01'
      AND pay_date < DATE '2026-01-01'
),

absence_summary AS (
    SELECT
        COUNT(*) AS total_absence_records,

        SUM(
            absence_end_date - absence_start_date + 1
        ) AS total_absence_days,

        COUNT(*) FILTER (
            WHERE absence_type = 'Sickness'
        ) AS sickness_records,

        SUM(
            absence_end_date - absence_start_date + 1
        ) FILTER (
            WHERE absence_type = 'Sickness'
        ) AS total_sickness_days

    FROM workforce.absence
)

SELECT
    e.total_employees,

    e.active_employees,

    x.total_leavers,

    ROUND(
        100.0 * x.total_leavers /
        NULLIF(
            (e.total_employees + e.active_employees)
            / 2.0, 0
        ), 2
    ) AS turnover_rate,

    ROUND(
        100.0 * e.active_employees /
        NULLIF(e.total_employees, 0), 2
    ) AS retention_rate,

    ROUND(p.total_gross_pay, 2)
        AS annual_gross_payroll,

    ROUND(p.total_overtime_pay, 2)
        AS annual_overtime_pay,

    ROUND(
        p.total_gross_pay - p.total_deductions, 2
    ) AS annual_net_payroll,

    ROUND(
        100.0 * p.total_overtime_pay /
        NULLIF(p.total_gross_pay, 0), 2
    ) AS overtime_percentage,

    a.total_absence_records,

    a.total_absence_days,

    a.sickness_records,

    a.total_sickness_days,

    ROUND(
        100.0 * a.total_sickness_days /
        NULLIF(a.total_absence_days, 0), 2
    ) AS sickness_share_of_absence

FROM employee_summary e

CROSS JOIN exit_summary x

CROSS JOIN payroll_summary p

CROSS JOIN absence_summary a;
