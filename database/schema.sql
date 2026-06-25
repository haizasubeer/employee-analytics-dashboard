-- Database Schema for Employee Analytics Dashboard (HR Performance Reporting System)
-- Target: SQLite

-- Drop tables in reverse order of dependencies if they exist (for clean migrations)
DROP TABLE IF EXISTS employee_projects;
DROP TABLE IF EXISTS projects;
DROP TABLE IF EXISTS salaries_history;
DROP TABLE IF EXISTS attendance;
DROP TABLE IF EXISTS performance_reviews;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS departments;

-- 1. Departments Table
CREATE TABLE departments (
    department_id INTEGER PRIMARY KEY AUTOINCREMENT,
    department_name VARCHAR(100) NOT NULL,
    location VARCHAR(100) NOT NULL,
    budget DECIMAL(15, 2) NOT NULL
);

-- 2. Employees Table
CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    hire_date DATE NOT NULL,
    job_title VARCHAR(100) NOT NULL,
    department_id INTEGER NULL,
    manager_id INTEGER NULL,
    salary DECIMAL(12, 2) NOT NULL,
    gender VARCHAR(20) NOT NULL,
    date_of_birth DATE NOT NULL,
    employment_status VARCHAR(20) NOT NULL DEFAULT 'active',
    FOREIGN KEY (department_id) REFERENCES departments(department_id) ON DELETE SET NULL,
    FOREIGN KEY (manager_id) REFERENCES employees(employee_id) ON DELETE SET NULL,
    CONSTRAINT chk_employment_status CHECK (employment_status IN ('active', 'resigned', 'terminated'))
);

-- 3. Performance Reviews Table
CREATE TABLE performance_reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    review_date DATE NOT NULL,
    reviewer_id INTEGER NULL,
    rating INTEGER NOT NULL,
    goals_met_pct DECIMAL(5, 2) NOT NULL,
    comments TEXT NULL,
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE,
    FOREIGN KEY (reviewer_id) REFERENCES employees(employee_id) ON DELETE SET NULL,
    CONSTRAINT chk_rating CHECK (rating BETWEEN 1 AND 5),
    CONSTRAINT chk_goals_met_pct CHECK (goals_met_pct BETWEEN 0.00 AND 100.00)
);

-- 4. Attendance Table
CREATE TABLE attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    date DATE NOT NULL,
    status VARCHAR(10) NOT NULL,
    hours_worked DECIMAL(4, 2) NOT NULL,
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE,
    CONSTRAINT chk_attendance_status CHECK (status IN ('present', 'absent', 'leave', 'wfh')),
    UNIQUE (employee_id, date)
);

-- 5. Salaries History Table
CREATE TABLE salaries_history (
    salary_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    effective_date DATE NOT NULL,
    salary DECIMAL(12, 2) NOT NULL,
    change_reason VARCHAR(50) NOT NULL,
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE,
    CONSTRAINT chk_change_reason CHECK (change_reason IN ('promotion', 'annual hike', 'correction'))
);

-- 6. Projects Table
CREATE TABLE projects (
    project_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name VARCHAR(100) NOT NULL,
    department_id INTEGER NULL,
    start_date DATE NOT NULL,
    end_date DATE NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    FOREIGN KEY (department_id) REFERENCES departments(department_id) ON DELETE SET NULL,
    CONSTRAINT chk_project_status CHECK (status IN ('active', 'completed', 'on hold', 'cancelled'))
);

-- 7. Employee Projects Junction Table
CREATE TABLE employee_projects (
    employee_id INTEGER NOT NULL,
    project_id INTEGER NOT NULL,
    role VARCHAR(100) NOT NULL,
    hours_allocated DECIMAL(5, 2) NOT NULL,
    PRIMARY KEY (employee_id, project_id),
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
);

-- INDEXES for performance tuning
CREATE INDEX idx_employees_dept ON employees(department_id);
CREATE INDEX idx_employees_manager ON employees(manager_id);
CREATE INDEX idx_performance_reviews_emp ON performance_reviews(employee_id);
CREATE INDEX idx_performance_reviews_date ON performance_reviews(review_date);
CREATE INDEX idx_attendance_date ON attendance(date);
CREATE INDEX idx_attendance_emp_date ON attendance(employee_id, date);
CREATE INDEX idx_salaries_history_emp ON salaries_history(employee_id);
CREATE INDEX idx_projects_dept ON projects(department_id);
