-- СУСК - Создание структуры базы данных

-- 1. Таблица ролей
CREATE TABLE IF NOT EXISTS role (
    role_id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL CHECK (name IN ('student', 'teacher', 'admin')),
    description TEXT
);

-- 2. Таблица пользователей
CREATE TABLE IF NOT EXISTS "user" (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    role_id INTEGER NOT NULL REFERENCES role(role_id),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Таблица статусов студентов
CREATE TABLE IF NOT EXISTS student_status (
    status_id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL
);

-- 4. Таблица студентов
CREATE TABLE IF NOT EXISTS student (
    student_id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE REFERENCES "user"(user_id),
    last_name VARCHAR(100) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    patronymic VARCHAR(100),
    group_name VARCHAR(50),
    admission_year INTEGER CHECK (admission_year > 2000 AND admission_year < 2100),
    status_id INTEGER REFERENCES student_status(status_id),
    contact_phone VARCHAR(20),
    contact_email VARCHAR(255),
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. Таблица преподавателей
CREATE TABLE IF NOT EXISTS teacher (
    teacher_id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE REFERENCES "user"(user_id),
    last_name VARCHAR(100) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    patronymic VARCHAR(100),
    department VARCHAR(255),
    contact_email VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE
);

-- 6. Таблица курсов
CREATE TABLE IF NOT EXISTS course (
    course_id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    teacher_id INTEGER NOT NULL REFERENCES teacher(teacher_id),
    hours_total INTEGER CHECK (hours_total > 0),
    hours_lecture INTEGER,
    hours_practice INTEGER,
    course_type VARCHAR(100),
    semester INTEGER CHECK (semester BETWEEN 1 AND 12),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 7. Таблица зачислений
CREATE TABLE IF NOT EXISTS enrollment (
    enrollment_id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES student(student_id),
    course_id INTEGER NOT NULL REFERENCES course(course_id),
    enrollment_date DATE NOT NULL DEFAULT CURRENT_DATE,
    completion_status VARCHAR(50) DEFAULT 'зачислен',
    final_grade INTEGER CHECK (final_grade IS NULL OR (final_grade BETWEEN 2 AND 5)),
    UNIQUE(student_id, course_id)
);

-- 8. Таблица оценок
CREATE TABLE IF NOT EXISTS grade (
    grade_id SERIAL PRIMARY KEY,
    enrollment_id INTEGER NOT NULL REFERENCES enrollment(enrollment_id),
    grade_value NUMERIC(5, 2) CHECK (grade_value >= 0 AND grade_value <= 100),
    grade_type VARCHAR(100) NOT NULL,
    assignment_name VARCHAR(255),
    graded_at DATE DEFAULT CURRENT_DATE,
    teacher_id INTEGER REFERENCES teacher(teacher_id),
    comment TEXT
);

-- 9. Таблица журнала аудита
CREATE TABLE IF NOT EXISTS audit_log (
    log_id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES "user"(user_id),
    action_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    table_name VARCHAR(100) NOT NULL,
    record_id INTEGER,
    action_type VARCHAR(20) NOT NULL CHECK (action_type IN ('INSERT', 'UPDATE', 'DELETE')),
    old_values JSONB,
    new_values JSONB,
    ip_address INET
);

-- 10. Вставка начальных данных
INSERT INTO role (name, description) VALUES
    ('student', 'Обучающийся. Может просматривать свои курсы и оценки.'),
    ('teacher', 'Преподаватель. Может управлять своими курсами, студентами и выставлять оценки.'),
    ('admin', 'Администратор системы. Полный доступ ко всем функциям и данным.')
ON CONFLICT (name) DO NOTHING;

INSERT INTO student_status (code, name) VALUES
    ('active', 'Активен'),
    ('academic_leave', 'В академическом отпуске'),
    ('expelled', 'Отчислен')
ON CONFLICT (code) DO NOTHING;

-- Создание индексов
CREATE INDEX IF NOT EXISTS idx_student_last_name ON student(last_name);
CREATE INDEX IF NOT EXISTS idx_student_group ON student(group_name);
CREATE INDEX IF NOT EXISTS idx_course_title ON course(title);
CREATE INDEX IF NOT EXISTS idx_user_username ON "user"(username);