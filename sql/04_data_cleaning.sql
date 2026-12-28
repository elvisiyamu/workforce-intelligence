-- Workforce Intelligence Project
-- Investigate payroll records after exit date

SELECT
    p.payroll_id,
    p.employee_id,
    e.first_name,
    e.last_name,
    x.exit_date,
    p.pay_date,
    p.basic_salary,
    p.overtime_pay,
    p.deductions
FROM workforce.payroll p
INNER JOIN workforce.employee_exits x
    ON p.employee_id = x.employee_id
INNER JOIN workforce.employees e
    ON p.employee_id = e.employee_id
WHERE p.pay_date > x.exit_date
ORDER BY p.employee_id, p.pay_date
LIMIT 10;

-- Calculate financial impact of payroll after exit date

SELECT
    COUNT(*) AS invalid_payroll_records,
    COUNT(DISTINCT p.employee_id) AS affected_employees,
    SUM(p.basic_salary) AS total_basic_salary,
    SUM(p.overtime_pay) AS total_overtime,
    SUM(p.deductions) AS total_deductions,
    SUM(p.basic_salary + p.overtime_pay)
        AS total_gross_pay,
    SUM(p.basic_salary + p.overtime_pay - p.deductions)
        AS total_net_pay
FROM workforce.payroll p
INNER JOIN workforce.employee_exits x
    ON p.employee_id = x.employee_id
WHERE p.pay_date > x.exit_date;

-- Archive payroll records after employee exit date

CREATE TABLE IF NOT EXISTS
    workforce.invalid_payroll AS
SELECT
    p.*,
    x.exit_date,
    'Payroll after exit date' AS rejection_reason,
    CURRENT_TIMESTAMP AS archived_at
FROM workforce.payroll p
INNER JOIN workforce.employee_exits x
    ON p.employee_id = x.employee_id
WHERE p.pay_date > x.exit_date;

-- Verify archived payroll records

SELECT COUNT(*) AS archived_records
FROM workforce.invalid_payroll;

-- Remove archived invalid payroll records

DELETE FROM workforce.payroll p
USING workforce.invalid_payroll i,
      workforce.employee_exits x
WHERE p.payroll_id = i.payroll_id
    AND p.employee_id = x.employee_id
    AND p.pay_date > x.exit_date;

    -- Verify remaining payroll records

SELECT COUNT(*) AS remaining_payroll_records
FROM workforce.payroll;

-- Validate payroll after cleaning

SELECT COUNT(*) AS invalid_payroll_records
FROM workforce.payroll p
INNER JOIN workforce.employee_exits x
    ON p.employee_id = x.employee_id
WHERE p.pay_date > x.exit_date;

-- Investigate absence records after employee exit

SELECT
    a.absence_id,
    a.employee_id,
    e.first_name,
    e.last_name,
    x.exit_date,
    a.absence_start_date,
    a.absence_end_date,
    a.absence_type,
    a.absence_end_date - a.absence_start_date + 1
        AS absence_days
FROM workforce.absence a
INNER JOIN workforce.employee_exits x
    ON a.employee_id = x.employee_id
INNER JOIN workforce.employees e
    ON a.employee_id = e.employee_id
WHERE a.absence_end_date > x.exit_date
ORDER BY a.employee_id, a.absence_start_date
LIMIT 10;

-- Classify invalid absence records

SELECT
    CASE
        WHEN a.absence_start_date > x.exit_date
            THEN 'Entire absence after exit'
        ELSE 'Absence overlaps exit date'
    END AS issue_type,
    COUNT(*) AS affected_records
FROM workforce.absence a
INNER JOIN workforce.employee_exits x
    ON a.employee_id = x.employee_id
WHERE a.absence_end_date > x.exit_date
GROUP BY 1
ORDER BY 1;

-- Archive invalid absence records

CREATE TABLE IF NOT EXISTS workforce.invalid_absence AS

SELECT
    a.*,
    x.exit_date,
    CASE
        WHEN a.absence_start_date > x.exit_date
            THEN 'Entire absence after exit'
        ELSE 'Absence overlaps exit date'
    END AS issue_type,
    CURRENT_TIMESTAMP AS archived_at
FROM workforce.absence a
INNER JOIN workforce.employee_exits x
    ON a.employee_id = x.employee_id
WHERE a.absence_end_date > x.exit_date;

-- Verify archived absence records

SELECT COUNT(*) AS archived_absence_records
FROM workforce.invalid_absence;

-- Remove absence records entirely after exit

DELETE FROM workforce.absence a
USING workforce.invalid_absence i,
      workforce.employee_exits x
WHERE a.absence_id = i.absence_id
    AND a.employee_id = x.employee_id
    AND i.issue_type = 'Entire absence after exit'
    AND a.absence_start_date > x.exit_date;

-- Verify remaining absence records

SELECT COUNT(*) AS remaining_absence_records
FROM workforce.absence;

-- Correct absence records overlapping exit dates

UPDATE workforce.absence a
SET absence_end_date = x.exit_date
FROM workforce.employee_exits x,
     workforce.invalid_absence i
WHERE a.employee_id = x.employee_id
    AND a.absence_id = i.absence_id
    AND i.issue_type = 'Absence overlaps exit date'
    AND a.absence_start_date <= x.exit_date
    AND a.absence_end_date > x.exit_date;

-- Validate absence records after cleaning

SELECT COUNT(*) AS invalid_absence_records
FROM workforce.absence a
INNER JOIN workforce.employee_exits x
    ON a.employee_id = x.employee_id
WHERE a.absence_end_date > x.exit_date;