-- Campus Skill Matching Database Schema
-- Run this once in MySQL before starting the app:
--   mysql -u root -p < schema.sql

CREATE DATABASE IF NOT EXISTS campus_match
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE campus_match;

-- Single users table for both students and professors
CREATE TABLE IF NOT EXISTS users (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(100) NOT NULL,
    email           VARCHAR(150) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    role            ENUM('student', 'professor') NOT NULL,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_role (role),
    INDEX idx_email (email)
);

-- Student profile: skills + the kind of campus job they want
CREATE TABLE IF NOT EXISTS student_profiles (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    user_id             INT NOT NULL UNIQUE,
    skills              TEXT,                   -- comma-separated, lowercase
    desired_job_type    VARCHAR(150),           -- e.g. "Research Assistant"
    year_of_study       VARCHAR(20),
    bio                 TEXT,
    updated_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Professor profile (lightweight; main content lives on job postings)
CREATE TABLE IF NOT EXISTS professor_profiles (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT NOT NULL UNIQUE,
    department      VARCHAR(150),
    bio             TEXT,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- A job/role a professor posts, with required skills
CREATE TABLE IF NOT EXISTS job_postings (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    professor_id        INT NOT NULL,
    title               VARCHAR(200) NOT NULL,
    description         TEXT,
    required_skills     TEXT,                   -- comma-separated, lowercase
    job_type            VARCHAR(150),           -- e.g. "Research Assistant"
    is_active           BOOLEAN DEFAULT TRUE,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (professor_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_active (is_active)
);

-- Applications students submit to job postings
CREATE TABLE IF NOT EXISTS applications (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    student_id      INT NOT NULL,
    job_id          INT NOT NULL,
    status          ENUM('pending', 'accepted', 'rejected') DEFAULT 'pending',
    message         TEXT,
    applied_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (job_id) REFERENCES job_postings(id) ON DELETE CASCADE,
    UNIQUE KEY uq_student_job (student_id, job_id)
);
