-- Create the database if it doesn't exist
CREATE DATABASE IF NOT EXISTS studsavior_db;
USE studsavior_db;

-- Create the students table
CREATE TABLE IF NOT EXISTS students (
    student_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT NOT NULL,
    gender VARCHAR(15) NOT NULL,
    department VARCHAR(100) NOT NULL,
    semester INT NOT NULL,
    attendance_percentage DECIMAL(5,2) NOT NULL,
    previous_grade DECIMAL(5,2) NOT NULL,
    current_grade DECIMAL(5,2) NOT NULL,
    study_hours_per_week DECIMAL(4,1) NOT NULL,
    assignment_completion DECIMAL(5,2) NOT NULL,
    internal_marks DECIMAL(5,2) NOT NULL,
    behavioral_score INT NOT NULL,
    absenteeism_count INT NOT NULL,
    family_support VARCHAR(20) NOT NULL,
    financial_stress VARCHAR(20) NOT NULL,
    risk_level VARCHAR(20) DEFAULT 'Low Risk',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create the predictions history table
CREATE TABLE IF NOT EXISTS predictions (
    prediction_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20) NOT NULL,
    predicted_performance DECIMAL(5,2) NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    risk_score DECIMAL(5,2) NOT NULL,
    identified_factors TEXT NOT NULL,
    recommendation TEXT NOT NULL,
    model_name VARCHAR(50) NOT NULL,
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);
