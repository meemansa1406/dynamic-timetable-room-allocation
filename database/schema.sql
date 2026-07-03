CREATE DATABASE IF NOT EXISTS timetable_system;
USE timetable_system;

-- Users table
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('admin', 'faculty') DEFAULT 'admin',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Subjects table
CREATE TABLE subjects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    subject_code VARCHAR(20) UNIQUE NOT NULL,
    subject_name VARCHAR(100) NOT NULL,
    credits INT NOT NULL,
    department ENUM('B.Tech', 'M.Tech', 'BCA', 'BBA') NOT NULL,
    semester INT NOT NULL
);

-- Faculty table
CREATE TABLE faculty (
    id INT AUTO_INCREMENT PRIMARY KEY,
    faculty_id VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    department ENUM('B.Tech', 'M.Tech', 'BCA', 'BBA') NOT NULL,
    specialization VARCHAR(100)
);

-- Rooms table
CREATE TABLE rooms (
    id INT AUTO_INCREMENT PRIMARY KEY,
    room_code VARCHAR(20) UNIQUE NOT NULL,
    room_name VARCHAR(50) NOT NULL,
    capacity INT NOT NULL,
    room_type ENUM('Lecture Hall', 'Lab', 'Seminar Hall') DEFAULT 'Lecture Hall',
    facilities TEXT
);

-- Batches table
CREATE TABLE batches (
    id INT AUTO_INCREMENT PRIMARY KEY,
    batch_code VARCHAR(20) UNIQUE NOT NULL,
    department ENUM('B.Tech', 'M.Tech', 'BCA', 'BBA') NOT NULL,
    semester INT NOT NULL,
    student_count INT NOT NULL
);

-- Timetable slots
CREATE TABLE timetable_slots (
    id INT AUTO_INCREMENT PRIMARY KEY,
    batch_id INT,
    subject_id INT,
    faculty_id INT,
    room_id INT,
    day_of_week ENUM('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'),
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    duration INT NOT NULL,
    FOREIGN KEY (batch_id) REFERENCES batches(id),
    FOREIGN KEY (subject_id) REFERENCES subjects(id),
    FOREIGN KEY (faculty_id) REFERENCES faculty(id),
    FOREIGN KEY (room_id) REFERENCES rooms(id),
    UNIQUE KEY unique_slot (room_id, day_of_week, start_time),
    UNIQUE KEY faculty_slot (faculty_id, day_of_week, start_time),
    UNIQUE KEY batch_slot (batch_id, day_of_week, start_time)
);

-- Constraints for optimization
CREATE TABLE constraints (
    id INT AUTO_INCREMENT PRIMARY KEY,
    faculty_id INT,
    unavailable_days TEXT,
    preferred_times TEXT,
    max_hours_per_day INT DEFAULT 6,
    FOREIGN KEY (faculty_id) REFERENCES faculty(id)
);

CREATE TABLE IF NOT EXISTS reservations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    room_id VARCHAR(50) NOT NULL,
    purpose VARCHAR(255) NOT NULL,
    reserved_by VARCHAR(100) NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (room_id) REFERENCES rooms(room_code)
);