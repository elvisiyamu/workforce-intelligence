-- Workforce Intelligence Project
-- Create departments table

CREATE TABLE IF NOT EXISTS workforce.departments (
    department_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL UNIQUE
);
-- Create employees table
CREATE TABLE IF NOT EXISTS workforce.employees (
    employee_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    department_id INTEGER  NOT NULL,
    job_title VARCHAR(150),
    hire_date DATE NOT NULL,
    employment_type VARCHAR(50) NOT NULL,
    employment_status VARCHAR(50),

    FOREIGN KEY (department_id) 
        REFERENCES workforce.departments(department_id)
);
-- Create payroll table

CREATE TABLE IF NOT EXISTS workforce.payroll (
    payroll_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    employee_id INTEGER NOT NULL,
    pay_date DATE NOT NULL,
    basic_salary NUMERIC(12,2) NOT NULL,
    overtime_pay NUMERIC(12,2) DEFAULT 0,
    deductions NUMERIC(12,2) DEFAULT 0,

    FOREIGN KEY (employee_id)
        REFERENCES workforce.employees(employee_id)
);
-- Create absence table

CREATE TABLE IF NOT EXISTS workforce.absence (
    absence_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    employee_id INTEGER NOT NULL,
    absence_start_date DATE NOT NULL,
    absence_end_date DATE NOT NULL,
    absence_type VARCHAR(100) NOT NULL,

    FOREIGN KEY (employee_id)
        REFERENCES workforce.employees(employee_id),

    CHECK (absence_end_date >= absence_start_date)
);
-- Create employee exits table

CREATE TABLE IF NOT EXISTS workforce.employee_exits (
    exit_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    employee_id INTEGER NOT NULL UNIQUE,
    exit_date DATE NOT NULL,
    exit_reason VARCHAR(150) NOT NULL,
    exit_type VARCHAR(50) NOT NULL,

    FOREIGN KEY (employee_id)
        REFERENCES workforce.employees(employee_id)
);