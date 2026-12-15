-- MySQL Database Initialization Script
-- Creates the employees database and table

CREATE DATABASE IF NOT EXISTS employees_db;
USE employees_db;

-- Create employees table (simpler schema compatible with kubectl exec)
CREATE TABLE IF NOT EXISTS employees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    department VARCHAR(50),
    position VARCHAR(50),
    salary DECIMAL(10, 2)
);

-- Insert sample data
INSERT INTO employees (first_name, last_name, email, department, position, salary) VALUES
('John', 'Doe', 'john.doe@example.com', 'Engineering', 'Software Engineer', 75000.00),
('Jane', 'Smith', 'jane.smith@example.com', 'Marketing', 'Marketing Manager', 85000.00);

-- Create indexes for performance
CREATE INDEX idx_department ON employees(department);
CREATE INDEX idx_email ON employees(email);

-- Grant permissions (for local development)
GRANT ALL PRIVILEGES ON employees_db.* TO 'employee_user'@'%';
FLUSH PRIVILEGES;