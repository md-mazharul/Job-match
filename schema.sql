-- Campus Skill Matching Database Schema
-- Fresh setup: mysql -u root -p < schema.sql
-- Docker: schema auto-applied on first container start via docker-entrypoint-initdb.d
-- Existing DB migration: run ALTER statements at the bottom of this file.

CREATE DATABASE IF NOT EXISTS campus_match
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE campus_match;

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

CREATE TABLE IF NOT EXISTS student_profiles (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    user_id             INT NOT NULL UNIQUE,
    college             VARCHAR(200),
    major               VARCHAR(150),
    skills              TEXT,
    desired_job_type    VARCHAR(150),
    year_of_study       VARCHAR(20),
    availability        TEXT,
    bio                 TEXT,
    resume_filename     VARCHAR(255),
    resume_data         LONGBLOB,
    updated_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS professor_profiles (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    user_id             INT NOT NULL UNIQUE,
    department          VARCHAR(150),
    preferred_college   VARCHAR(200),
    preferred_major     VARCHAR(150),
    looking_for         VARCHAR(150),
    bio                 TEXT,
    updated_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS job_postings (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    professor_id        INT NOT NULL,
    title               VARCHAR(200) NOT NULL,
    description         TEXT,
    required_skills     TEXT,
    job_type            VARCHAR(150),
    is_active           BOOLEAN DEFAULT TRUE,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (professor_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_active (is_active)
);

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

-- ---- Migration for existing databases (skip if running fresh) ----
-- ALTER TABLE student_profiles
--     ADD COLUMN IF NOT EXISTS college           VARCHAR(200)  AFTER user_id,
--     ADD COLUMN IF NOT EXISTS major             VARCHAR(150)  AFTER college,
--     ADD COLUMN IF NOT EXISTS availability      TEXT          AFTER year_of_study,
--     ADD COLUMN IF NOT EXISTS resume_filename   VARCHAR(255)  AFTER bio,
--     ADD COLUMN IF NOT EXISTS resume_data       LONGBLOB      AFTER resume_filename;
--
-- ALTER TABLE professor_profiles
--     ADD COLUMN IF NOT EXISTS preferred_college VARCHAR(200) AFTER department,
--     ADD COLUMN IF NOT EXISTS preferred_major   VARCHAR(150) AFTER preferred_college,
--     ADD COLUMN IF NOT EXISTS looking_for       VARCHAR(150) AFTER preferred_major;
