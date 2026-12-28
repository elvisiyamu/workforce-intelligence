-- Workforce Intelligence Project
-- Insert department records

INSERT INTO workforce.departments (department_name)
VALUES
    ('Human Resources'),
    ('Finance'),
    ('Information Technology'),
    ('Operations'),
    ('Customer Services'),
    ('Waste Management'),
    ('Procurement'),
    ('Legal Services')
ON CONFLICT (department_name) DO NOTHING;
-- Generate 500 fictional employee records

INSERT INTO workforce.employees (
    first_name,
    last_name,
    department_id,
    job_title,
    hire_date,
    employment_type,
    employment_status
)
SELECT
    'Employee_' || n,
    'Surname_' || n,
    (1 + FLOOR(RANDOM() * 8))::INTEGER,
    (ARRAY[
        'Officer',
        'Analyst',
        'Manager',
        'Administrator',
        'Assistant',
        'Team Leader'
    ])[1 + FLOOR(RANDOM() * 6)::INTEGER],
    DATE '2018-01-01' + FLOOR(RANDOM() * 2557)::INTEGER,
    (ARRAY[
        'Permanent',
        'Fixed Term',
        'Part Time'
    ])[1 + FLOOR(RANDOM() * 3)::INTEGER],
    'Active'
FROM generate_series(1, 500) AS g(n)
WHERE NOT EXISTS (
    SELECT 1
    FROM workforce.employees
);
-- Generate monthly payroll records

INSERT INTO workforce.payroll (
    employee_id,
    pay_date,
    basic_salary,
    overtime_pay,
    deductions
)
SELECT
    e.employee_id,
    m.pay_date::DATE,
    CASE e.job_title
        WHEN 'Manager' THEN 4500
        WHEN 'Team Leader' THEN 3500
        WHEN 'Analyst' THEN 3200
        WHEN 'Officer' THEN 2800
        WHEN 'Administrator' THEN 2400
        ELSE 2000
    END,
    ROUND((RANDOM() * 500)::NUMERIC, 2),
    ROUND((RANDOM() * 600 + 200)::NUMERIC, 2)
FROM workforce.employees e
CROSS JOIN generate_series(
    DATE '2025-01-01',
    DATE '2025-12-01',
    INTERVAL '1 month'
) AS m(pay_date)
WHERE NOT EXISTS (
    SELECT 1
    FROM workforce.payroll
);
-- Generate employee absence records

INSERT INTO workforce.absence (
    employee_id,
    absence_start_date,
    absence_end_date,
    absence_type
)
SELECT
    employee_id,
    start_date,
    start_date + duration - 1,
    absence_type
FROM (
    SELECT
        e.employee_id,
        DATE '2025-01-01' +
            FLOOR(RANDOM() * 350)::INTEGER
            AS start_date,
        (1 + FLOOR(RANDOM() * 10))::INTEGER
            AS duration,
        (ARRAY[
            'Sickness',
            'Annual Leave',
            'Emergency Leave',
            'Unpaid Leave'
        ])[1 + FLOOR(RANDOM() * 4)::INTEGER]
            AS absence_type
    FROM workforce.employees e
    CROSS JOIN generate_series(1, 3)
) AS absence_data
WHERE NOT EXISTS (
    SELECT 1 FROM workforce.absence
);
-- Generate employee exit records

INSERT INTO workforce.employee_exits (
    employee_id,
    exit_date,
    exit_reason,
    exit_type
)
SELECT
    employee_id,
    DATE '2025-01-01' +
        FLOOR(RANDOM() * 365)::INTEGER,
    exit_reason,
    CASE
        WHEN exit_reason IN (
            'Resignation', 'Retirement'
        ) THEN 'Voluntary'
        ELSE 'Involuntary'
    END
FROM (
    SELECT
        employee_id,
        (ARRAY[
            'Resignation',
            'Retirement',
            'Redundancy',
            'Dismissal'
        ])[1 + FLOOR(RANDOM() * 4)::INTEGER]
            AS exit_reason
    FROM workforce.employees
    ORDER BY RANDOM()
    LIMIT 50
) AS exit_data
WHERE NOT EXISTS (
    SELECT 1 FROM workforce.employee_exits
);
-- Update employment status for leavers

UPDATE workforce.employees
SET employment_status = 'Inactive'
WHERE employee_id IN (
    SELECT employee_id
    FROM workforce.employee_exits
);
