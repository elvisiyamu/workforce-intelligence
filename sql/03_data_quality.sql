-- Workforce Intelligence Project
-- Data Quality and Validation

-- Check record counts across all tables

SELECT 'Departments' AS table_name,
       COUNT(*) AS total_records
FROM workforce.departments

UNION ALL

SELECT 'Employees', COUNT(*)
FROM workforce.employees

UNION ALL

SELECT 'Payroll', COUNT(*)
FROM workforce.payroll

UNION ALL

SELECT 'Absence', COUNT(*)
FROM workforce.absence

UNION ALL

SELECT 'Employee Exits', COUNT(*)
FROM workforce.employee_exits;

-- Check missing values in employees table

SELECT
    COUNT(*) - COUNT(first_name) AS missing_first_name,
    COUNT(*) - COUNT(last_name) AS missing_last_name,
    COUNT(*) - COUNT(department_id) AS missing_department,
    COUNT(*) - COUNT(job_title) AS missing_job_title,
    COUNT(*) - COUNT(hire_date) AS missing_hire_date,
    COUNT(*) - COUNT(employment_type) AS missing_employment_type,
    COUNT(*) - COUNT(employment_status) AS missing_status
FROM workforce.employees;

-- Check duplicate monthly payroll records

SELECT
    employee_id,
    pay_date,
    COUNT(*) AS duplicate_count
FROM workforce.payroll
GROUP BY employee_id, pay_date
HAVING COUNT(*) > 1;

-- Check referential integrity across tables

SELECT 'Employees without department' AS quality_check,
    COUNT(*) AS invalid_records
FROM workforce.employees e
LEFT JOIN workforce.departments d
    ON e.department_id = d.department_id
WHERE d.department_id IS NULL

UNION ALL

SELECT 'Payroll without employee', COUNT(*)
FROM workforce.payroll p
LEFT JOIN workforce.employees e
    ON p.employee_id = e.employee_id
WHERE e.employee_id IS NULL

UNION ALL

SELECT 'Absence without employee', COUNT(*)
FROM workforce.absence a
LEFT JOIN workforce.employees e
    ON a.employee_id = e.employee_id
WHERE e.employee_id IS NULL

UNION ALL

SELECT 'Exit without employee', COUNT(*)
FROM workforce.employee_exits x
LEFT JOIN workforce.employees e
    ON x.employee_id = e.employee_id
WHERE e.employee_id IS NULL;

-- Business rule validation

SELECT 'Invalid basic salary' AS quality_check,
    COUNT(*) AS invalid_records
FROM workforce.payroll
WHERE basic_salary <= 0

UNION ALL

SELECT 'Negative overtime pay', COUNT(*)
FROM workforce.payroll
WHERE overtime_pay < 0

UNION ALL

SELECT 'Negative deductions', COUNT(*)
FROM workforce.payroll
WHERE deductions < 0

UNION ALL

SELECT 'Negative net pay', COUNT(*)
FROM workforce.payroll
WHERE basic_salary + overtime_pay - deductions < 0

UNION ALL

SELECT 'Invalid employment status', COUNT(*)
FROM workforce.employees
WHERE employment_status NOT IN ('Active', 'Inactive')
   OR employment_status IS NULL

UNION ALL

SELECT 'Leavers still marked as active', COUNT(*)
FROM workforce.employees e
INNER JOIN workforce.employee_exits x
    ON e.employee_id = x.employee_id
WHERE e.employment_status = 'Active'

UNION ALL

SELECT 'Inactive employees without exit record', COUNT(*)
FROM workforce.employees e
LEFT JOIN workforce.employee_exits x
    ON e.employee_id = x.employee_id
WHERE e.employment_status = 'Inactive'
    AND x.employee_id IS NULL;

    -- Date consistency validation

SELECT 'Payroll before hire date' AS quality_check,
    COUNT(*) AS invalid_records
FROM workforce.payroll p
INNER JOIN workforce.employees e
    ON p.employee_id = e.employee_id
WHERE p.pay_date < e.hire_date

UNION ALL

SELECT 'Payroll after exit date', COUNT(*)
FROM workforce.payroll p
INNER JOIN workforce.employee_exits x
    ON p.employee_id = x.employee_id
WHERE p.pay_date > x.exit_date

UNION ALL

SELECT 'Absence before hire date', COUNT(*)
FROM workforce.absence a
INNER JOIN workforce.employees e
    ON a.employee_id = e.employee_id
WHERE a.absence_start_date < e.hire_date

UNION ALL

SELECT 'Absence after exit date', COUNT(*)
FROM workforce.absence a
INNER JOIN workforce.employee_exits x
    ON a.employee_id = x.employee_id
WHERE a.absence_end_date > x.exit_date

UNION ALL

SELECT 'Exit before hire date', COUNT(*)
FROM workforce.employee_exits x
INNER JOIN workforce.employees e
    ON x.employee_id = e.employee_id
WHERE x.exit_date < e.hire_date

UNION ALL

SELECT 'Invalid absence dates', COUNT(*)
FROM workforce.absence
WHERE absence_end_date < absence_start_date;