-- Обновление пользователей с правильными паролями
-- Пароль для всех: password123 (хеш: sha256)

-- Очистка старых данных
DELETE FROM grade WHERE grade_id > 0;
DELETE FROM enrollment WHERE enrollment_id > 0;
DELETE FROM student WHERE student_id > 0;
DELETE FROM course WHERE course_id > 0;
DELETE FROM teacher WHERE teacher_id > 0;
DELETE FROM "user" WHERE user_id > 0;
DELETE FROM student_status WHERE status_id > 0;
DELETE FROM role WHERE role_id > 0;

-- Вставляем роли
INSERT INTO role (name, description) VALUES
    ('student', 'Обучающийся'),
    ('teacher', 'Преподаватель'),
    ('admin', 'Администратор системы');

-- Вставляем статусы студентов
INSERT INTO student_status (code, name) VALUES
    ('active', 'Активен'),
    ('academic_leave', 'В академическом отпуске'),
    ('expelled', 'Отчислен');

-- Вставляем пользователей (пароли: password123, хэш SHA-256)
INSERT INTO "user" (username, password_hash, email, role_id, is_active) VALUES
    ('admin', 'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f', 'admin@vlsu.ru', 
        (SELECT role_id FROM role WHERE name = 'admin'), TRUE),
    ('teacher_ivanov', 'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f', 'ivanov@vlsu.ru',
        (SELECT role_id FROM role WHERE name = 'teacher'), TRUE),
    ('student_petrov', 'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f', 'petrov@vlsu.ru',
        (SELECT role_id FROM role WHERE name = 'student'), TRUE);

-- Создаем преподавателя
INSERT INTO teacher (user_id, last_name, first_name, patronymic, department, contact_email) VALUES
    ((SELECT user_id FROM "user" WHERE username = 'teacher_ivanov'),
     'Иванов', 'Петр', 'Сергеевич', 'Кафедра информатики и ЗИ', 'p.ivanov@vlsu.ru');

-- Создаем студента
INSERT INTO student (user_id, last_name, first_name, patronymic, group_name, admission_year, status_id, contact_email) VALUES
    ((SELECT user_id FROM "user" WHERE username = 'student_petrov'),
     'Петров', 'Алексей', 'Дмитриевич', 'ИБ-123', 2023,
     (SELECT status_id FROM student_status WHERE code = 'active'),
     'a.petrov@vlsu.ru');

-- Создаем учебный курс (преподаватель Иванов)
INSERT INTO course (title, description, teacher_id, hours_total, hours_lecture, hours_practice, course_type, semester, is_active) VALUES
    ('Базы данных', 'Основы проектирования и работы с базами данных',
     (SELECT teacher_id FROM teacher WHERE last_name = 'Иванов'),
     144, 72, 72, 'Обязательный', 4, TRUE),
    ('Информационная безопасность', 'Защита информации и криптография',
     (SELECT teacher_id FROM teacher WHERE last_name = 'Иванов'),
     108, 54, 54, 'Обязательный', 5, TRUE);

-- Создаем еще одного преподавателя и курс
INSERT INTO "user" (username, password_hash, email, role_id, is_active) VALUES
    ('teacher_smirnova', 'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f', 'smirnova@vlsu.ru',
        (SELECT role_id FROM role WHERE name = 'teacher'), TRUE);

INSERT INTO teacher (user_id, last_name, first_name, patronymic, department, contact_email) VALUES
    ((SELECT user_id FROM "user" WHERE username = 'teacher_smirnova'),
     'Смирнова', 'Ольга', 'Владимировна', 'Кафедра программирования', 'o.smirnova@vlsu.ru');

INSERT INTO course (title, description, teacher_id, hours_total, hours_lecture, hours_practice, course_type, semester, is_active) VALUES
    ('Python программирование', 'Основы программирования на Python',
     (SELECT teacher_id FROM teacher WHERE last_name = 'Смирнова'),
     72, 36, 36, 'Факультативный', 3, TRUE);

-- Создаем еще студентов
INSERT INTO "user" (username, password_hash, email, role_id, is_active) VALUES
    ('student_sidorov', 'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f', 'sidorov@vlsu.ru',
        (SELECT role_id FROM role WHERE name = 'student'), TRUE),
    ('student_ivanova', 'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f', 'ivanova@vlsu.ru',
        (SELECT role_id FROM role WHERE name = 'student'), TRUE);

INSERT INTO student (user_id, last_name, first_name, patronymic, group_name, admission_year, status_id, contact_email) VALUES
    ((SELECT user_id FROM "user" WHERE username = 'student_sidorov'),
     'Сидоров', 'Иван', 'Петрович', 'ИБ-122', 2023,
     (SELECT status_id FROM student_status WHERE code = 'active'),
     'i.sidorov@vlsu.ru'),
    ((SELECT user_id FROM "user" WHERE username = 'student_ivanova'),
     'Иванова', 'Мария', 'Сергеевна', 'ИБ-123', 2023,
     (SELECT status_id FROM student_status WHERE code = 'active'),
     'm.ivanova@vlsu.ru');

-- Зачисляем студентов на курсы
INSERT INTO enrollment (student_id, course_id, enrollment_date, completion_status) VALUES
    ((SELECT student_id FROM student WHERE last_name = 'Петров'),
     (SELECT course_id FROM course WHERE title = 'Базы данных'),
     '2025-09-01', 'зачислен'),
    ((SELECT student_id FROM student WHERE last_name = 'Сидоров'),
     (SELECT course_id FROM course WHERE title = 'Базы данных'),
     '2025-09-01', 'зачислен'),
    ((SELECT student_id FROM student WHERE last_name = 'Иванова'),
     (SELECT course_id FROM course WHERE title = 'Python программирование'),
     '2025-09-01', 'зачислен');

-- Добавляем оценки
INSERT INTO grade (enrollment_id, grade_value, grade_type, assignment_name, graded_at, teacher_id) VALUES
    ((SELECT enrollment_id FROM enrollment WHERE student_id = 
        (SELECT student_id FROM student WHERE last_name = 'Петров')),
     85.5, 'Лабораторная работа', 'ЛР №1: Проектирование БД', 
     '2025-09-15',
     (SELECT teacher_id FROM teacher WHERE last_name = 'Иванов')),
    ((SELECT enrollment_id FROM enrollment WHERE student_id = 
        (SELECT student_id FROM student WHERE last_name = 'Сидоров')),
     92.0, 'Лабораторная работа', 'ЛР №1: Проектирование БД', 
     '2025-09-15',
     (SELECT teacher_id FROM teacher WHERE last_name = 'Иванов'));

-- Проверка данных
SELECT 'Роли:' as "Проверка";
SELECT * FROM role;

SELECT 'Пользователи:' as "Проверка";
SELECT u.user_id, u.username, u.email, r.name as role FROM "user" u JOIN role r ON u.role_id = r.role_id;

SELECT 'Студенты:' as "Проверка";
SELECT s.student_id, s.last_name, s.first_name, s.group_name, ss.name as status 
FROM student s 
JOIN student_status ss ON s.status_id = ss.status_id
ORDER BY s.last_name;

SELECT 'Курсы:' as "Проверка";
SELECT c.course_id, c.title, t.last_name as teacher, c.course_type, c.semester, c.is_active
FROM course c
LEFT JOIN teacher t ON c.teacher_id = t.teacher_id
ORDER BY c.title;