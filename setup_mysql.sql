-- ============================================================
--  Student Management System - MySQL Setup Script
--  Run this in your MySQL client before starting Django
-- ============================================================

-- 1. Create the database
CREATE DATABASE IF NOT EXISTS student_management_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

-- 2. Create a dedicated user (optional but recommended)
--    Replace 'your_password' with a strong password
CREATE USER IF NOT EXISTS 'sms_user'@'localhost' IDENTIFIED BY 'your_password';

-- 3. Grant privileges
GRANT ALL PRIVILEGES ON student_management_db.* TO 'sms_user'@'localhost';
FLUSH PRIVILEGES;

-- 4. Use the database
USE student_management_db;

-- ============================================================
--  NOTE: Django migrations will create all tables automatically.
--  Just run:
--      python manage.py makemigrations
--      python manage.py migrate
--      python manage.py createsuperuser
-- ============================================================
