
-- ============================================
-- WORKFORCE INTELLIGENCE PROJECT
-- 06 - SQL Reporting Views
-- ============================================

-- 10.1 Create reporting schema

CREATE SCHEMA IF NOT EXISTS reporting;



-- ============================================
-- 10.5 Executive Workforce KPI View
-- ============================================

CREATE OR REPLACE VIEW reporting.vw_executive_kpis AS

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



-- ============================================
-- 10.6 Departmental Workforce Performance View
-- ============================================

CREATE OR REPLACE VIEW
reporting.vw_department_performance AS

WITH employee_summary AS (
    SELECT
        department_id,
        COUNT(*) AS total_employees,

        COUNT(*) FILTER (
            WHERE employment_status = 'Active'
        ) AS active_employees

    FROM workforce.employees
    GROUP BY department_id
),

exit_summary AS (
    SELECT
        e.department_id,
        COUNT(*) AS total_leavers

    FROM workforce.employee_exits x

    JOIN workforce.employees e
        ON x.employee_id = e.employee_id

    WHERE x.exit_date >= DATE '2025-01-01'
      AND x.exit_date < DATE '2026-01-01'

    GROUP BY e.department_id
),

payroll_summary AS (
    SELECT
        e.department_id,

        SUM(p.basic_salary + p.overtime_pay)
            AS total_gross_pay,

        SUM(p.overtime_pay)
            AS total_overtime_pay,

        SUM(p.deductions)
            AS total_deductions

    FROM workforce.payroll p

    JOIN workforce.employees e
        ON p.employee_id = e.employee_id

    WHERE p.pay_date >= DATE '2025-01-01'
      AND p.pay_date < DATE '2026-01-01'

    GROUP BY e.department_id
),

absence_summary AS (
    SELECT
        e.department_id,

        COUNT(*) AS absence_records,

        SUM(
            a.absence_end_date
            - a.absence_start_date + 1
        ) AS total_absence_days,

        COUNT(*) FILTER (
            WHERE a.absence_type = 'Sickness'
        ) AS sickness_records,

        SUM(
            a.absence_end_date
            - a.absence_start_date + 1
        ) FILTER (
            WHERE a.absence_type = 'Sickness'
        ) AS total_sickness_days

    FROM workforce.absence a

    JOIN workforce.employees e
        ON a.employee_id = e.employee_id

    GROUP BY e.department_id
)

SELECT
    d.department_id,
    d.department_name,

    COALESCE(e.total_employees, 0)
        AS total_employees,

    COALESCE(e.active_employees, 0)
        AS active_employees,

    COALESCE(x.total_leavers, 0)
        AS total_leavers,

    ROUND(
        100.0 * COALESCE(x.total_leavers, 0)
        / NULLIF(
            (e.total_employees + e.active_employees)
            / 2.0, 0
        ), 2
    ) AS turnover_rate,

    ROUND(
        100.0 * e.active_employees
        / NULLIF(e.total_employees, 0), 2
    ) AS retention_rate,

    ROUND(COALESCE(p.total_gross_pay, 0), 2)
        AS annual_gross_payroll,

    ROUND(COALESCE(p.total_overtime_pay, 0), 2)
        AS annual_overtime_pay,

    ROUND(
        COALESCE(p.total_gross_pay, 0)
        - COALESCE(p.total_deductions, 0), 2
    ) AS annual_net_payroll,

    ROUND(
        100.0 * p.total_overtime_pay
        / NULLIF(p.total_gross_pay, 0), 2
    ) AS overtime_percentage,

    COALESCE(a.absence_records, 0)
        AS absence_records,

    COALESCE(a.total_absence_days, 0)
        AS total_absence_days,

    COALESCE(a.sickness_records, 0)
        AS sickness_records,

    COALESCE(a.total_sickness_days, 0)
        AS total_sickness_days,

    ROUND(
        COALESCE(a.total_absence_days, 0)::NUMERIC
        / NULLIF(e.total_employees, 0), 2
    ) AS absence_days_per_employee

FROM workforce.departments d

LEFT JOIN employee_summary e
    ON d.department_id = e.department_id

LEFT JOIN exit_summary x
    ON d.department_id = x.department_id

LEFT JOIN payroll_summary p
    ON d.department_id = p.department_id

LEFT JOIN absence_summary a
    ON d.department_id = a.department_id;



-- ============================================
-- 10.8 Monthly Workforce Trends Reporting View
-- ============================================

CREATE OR REPLACE VIEW
reporting.vw_monthly_workforce_trends AS

WITH months AS (
    SELECT
        generate_series(
            DATE '2025-01-01',
            DATE '2025-12-01',
            INTERVAL '1 month'
        )::DATE AS month_start
),

employee_history AS (
    SELECT
        e.employee_id,
        e.hire_date,
        MIN(x.exit_date) AS exit_date

    FROM workforce.employees e

    LEFT JOIN workforce.employee_exits x
        ON e.employee_id = x.employee_id

    GROUP BY
        e.employee_id,
        e.hire_date
),

monthly_workforce AS (
    SELECT
        m.month_start,

        COUNT(e.employee_id) FILTER (
            WHERE e.hire_date < m.month_start
              AND (
                  e.exit_date IS NULL
                  OR e.exit_date >= m.month_start
              )
        ) AS opening_headcount,

        COUNT(e.employee_id) FILTER (
            WHERE e.hire_date <
                m.month_start + INTERVAL '1 month'
              AND (
                  e.exit_date IS NULL
                  OR e.exit_date >=
                     m.month_start + INTERVAL '1 month'
              )
        ) AS closing_headcount,

        COUNT(e.employee_id) FILTER (
            WHERE e.hire_date >= m.month_start
              AND e.hire_date <
                  m.month_start + INTERVAL '1 month'
        ) AS new_hires,

        COUNT(e.employee_id) FILTER (
            WHERE e.exit_date >= m.month_start
              AND e.exit_date <
                  m.month_start + INTERVAL '1 month'
        ) AS total_leavers

    FROM months m

    LEFT JOIN employee_history e
        ON TRUE

    GROUP BY m.month_start
)

SELECT
    month_start,

    TO_CHAR(month_start, 'Mon')
        AS month_name,

    EXTRACT(MONTH FROM month_start)::INTEGER
        AS month_number,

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

FROM monthly_workforce;



-- ============================================
-- 10.9 Monthly Payroll Trends Reporting View
-- ============================================

CREATE OR REPLACE VIEW
reporting.vw_monthly_payroll_trends AS

WITH monthly_payroll AS (
    SELECT
        DATE_TRUNC('month', pay_date)::DATE
            AS payroll_month,

        COUNT(DISTINCT employee_id)
            AS employees_paid,

        COUNT(*) AS payroll_records,

        SUM(basic_salary)
            AS total_basic_salary,

        SUM(overtime_pay)
            AS total_overtime_pay,

        SUM(basic_salary + overtime_pay)
            AS total_gross_pay,

        SUM(deductions)
            AS total_deductions,

        SUM(
            basic_salary + overtime_pay
            - deductions
        ) AS total_net_pay

    FROM workforce.payroll

    WHERE pay_date >= DATE '2025-01-01'
      AND pay_date < DATE '2026-01-01'

    GROUP BY DATE_TRUNC('month', pay_date)
),

payroll_comparison AS (
    SELECT
        *,

        LAG(total_gross_pay) OVER (
            ORDER BY payroll_month
        ) AS previous_month_gross_pay

    FROM monthly_payroll
)

SELECT
    payroll_month,

    TO_CHAR(payroll_month, 'Mon')
        AS month_name,

    EXTRACT(MONTH FROM payroll_month)::INTEGER
        AS month_number,

    employees_paid,
    payroll_records,

    ROUND(total_basic_salary, 2)
        AS total_basic_salary,

    ROUND(total_overtime_pay, 2)
        AS total_overtime_pay,

    ROUND(total_gross_pay, 2)
        AS total_gross_pay,

    ROUND(total_deductions, 2)
        AS total_deductions,

    ROUND(total_net_pay, 2)
        AS total_net_pay,

    ROUND(
        total_gross_pay /
        NULLIF(employees_paid, 0), 2
    ) AS average_gross_pay,

    ROUND(
        100.0 * total_overtime_pay /
        NULLIF(total_gross_pay, 0), 2
    ) AS overtime_percentage,

    ROUND(previous_month_gross_pay, 2)
        AS previous_month_gross_pay,

    ROUND(
        total_gross_pay - previous_month_gross_pay,
        2
    ) AS monthly_payroll_change,

    ROUND(
        100.0 *
        (total_gross_pay - previous_month_gross_pay)
        / NULLIF(previous_month_gross_pay, 0), 2
    ) AS monthly_payroll_change_percentage

FROM payroll_comparison;



-- ============================================
-- 10.10 Monthly Absence Reporting View
-- ============================================

CREATE OR REPLACE VIEW
reporting.vw_monthly_absence_trends AS

WITH monthly_absence AS (
    SELECT
        DATE_TRUNC(
            'month', absence_start_date
        )::DATE AS absence_month,

        COUNT(*) AS total_absence_records,

        COUNT(DISTINCT employee_id)
            AS employees_affected,

        SUM(
            absence_end_date
            - absence_start_date + 1
        ) AS total_absence_days,

        COUNT(*) FILTER (
            WHERE absence_type = 'Sickness'
        ) AS sickness_records,

        COALESCE(
            SUM(
                absence_end_date
                - absence_start_date + 1
            ) FILTER (
                WHERE absence_type = 'Sickness'
            ), 0
        ) AS total_sickness_days

    FROM workforce.absence

    WHERE absence_start_date >= DATE '2025-01-01'
      AND absence_start_date < DATE '2026-01-01'

    GROUP BY DATE_TRUNC(
        'month', absence_start_date
    )
),

absence_comparison AS (
    SELECT
        *,

        LAG(total_sickness_days) OVER (
            ORDER BY absence_month
        ) AS previous_month_sickness_days

    FROM monthly_absence
)

SELECT
    absence_month,

    TO_CHAR(absence_month, 'Mon')
        AS month_name,

    EXTRACT(MONTH FROM absence_month)::INTEGER
        AS month_number,

    total_absence_records,
    employees_affected,
    total_absence_days,
    sickness_records,
    total_sickness_days,

    total_absence_days - total_sickness_days
        AS non_sickness_absence_days,

    ROUND(
        100.0 * total_sickness_days /
        NULLIF(total_absence_days, 0), 2
    ) AS sickness_share_of_absence,

    ROUND(
        1.0 * total_absence_days /
        NULLIF(employees_affected, 0), 2
    ) AS average_days_per_affected_employee,

    previous_month_sickness_days,

    total_sickness_days
        - previous_month_sickness_days
        AS monthly_sickness_change,

    ROUND(
        100.0 *
        (total_sickness_days
        - previous_month_sickness_days)
        / NULLIF(previous_month_sickness_days, 0),
        2
    ) AS monthly_sickness_change_percentage

FROM absence_comparison;

-- 10.11 Workforce Risk Reporting View

CREATE OR REPLACE VIEW
reporting.vw_workforce_risk AS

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
