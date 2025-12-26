-- Наполнение базы тестовыми данными

-- 1. Создаем администратора (пароль: admin123)
INSERT INTO "user" (username, password_hash, email, role_id, is_active) VALUES
    ('admin', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'admin@vlsu.ru', 
        (SELECT role_id FROM role WHERE name = 'admin'), TRUE)
ON CONFLICT (username) DO NOTHING;

-- 2. Создаем преподавателя (пароль: teacher123)
INSERT INTO "user" (username, password_hash, email, role_id, is_active) VALUES
    ('ivanov_ps', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'ivanov@vlsu.ru',
        (SELECT role_id FROM role WHERE name = 'teacher'), TRUE)
ON CONFLICT (username) DO NOTHING;

-- 3. Создаем студента (пароль: student123)
INSERT INTO "user" (username, password_hash, email, role_id, is_active) VALUES
    ('petrov_ad', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'petrov@vlsu.ru',
        (SELECT role_id FROM role WHERE name = 'student'), TRUE)
ON CONFLICT (username) DO NOTHING;

-- 4. Создаем преподавателя
INSERT INTO teacher (user_id, last_name, first_name, patronymic, department, contact_email) VALUES
    ((SELECT user_id FROM "user" WHERE username = 'ivanov_ps'),
     'Иванов', 'Петр', 'Сергеевич', 'Кафедра информатики и ЗИ', 'p.ivanov@vlsu.ru');

-- 5. Создаем студента
INSERT INTO student (user_id, last_name, first_name, patronymic, group_name, admission_year, status_id, contact_email) VALUES
    ((SELECT user_id FROM "user" WHERE username = 'petrov_ad'),
     'Петров', 'Алексей', 'Дмитриевич', 'ИБ-123', 2023,
     (SELECT status_id FROM student_status WHERE code = 'active'),
     'a.petrov@vlsu.ru');

-- 6. Создаем учебный курс
INSERT INTO course (title, description, teacher_id, hours_total, hours_lecture, hours_practice, course_type, semester, is_active) VALUES
    ('Базы данных', 'Основы проектирования и работы с базами данных',
     (SELECT teacher_id FROM teacher WHERE last_name = 'Иванов'),
     144, 72, 72, 'Обязательный', 4, TRUE);

-- 7. Зачисляем студента на курс
INSERT INTO enrollment (student_id, course_id, enrollment_date, completion_status) VALUES
    ((SELECT student_id FROM student WHERE last_name = 'Петров'),
     (SELECT course_id FROM course WHERE title = 'Базы данных'),
     '2025-09-01', 'зачислен');

-- 8. Добавляем оценку
INSERT INTO grade (enrollment_id, grade_value, grade_type, assignment_name, graded_at, teacher_id) VALUES
    ((SELECT enrollment_id FROM enrollment WHERE student_id = 
        (SELECT student_id FROM student WHERE last_name = 'Петров')),
     85.5, 'Лабораторная работа', 'ЛР №1: Проектирование БД', 
     '2025-09-15',
     (SELECT teacher_id FROM teacher WHERE last_name = 'Иванов'));