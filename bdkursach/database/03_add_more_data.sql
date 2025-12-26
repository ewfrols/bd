/*
Добавление тестовых данных для демонстрации
*/

-- Добавляем больше студентов
INSERT INTO student (last_name, first_name, patronymic, group_name, admission_year, status_id, contact_email) VALUES
    ('Смирнов', 'Иван', 'Петрович', 'ИБ-121', 2022, 
        (SELECT status_id FROM student_status WHERE code = 'active'),
        'i.smirnov@vlsu.ru'),
    ('Кузнецова', 'Мария', 'Сергеевна', 'ИБ-122', 2023,
        (SELECT status_id FROM student_status WHERE code = 'active'),
        'm.kuznetsova@vlsu.ru'),
    ('Попов', 'Дмитрий', 'Алексеевич', 'ИБ-123', 2023,
        (SELECT status_id FROM student_status WHERE code = 'academic_leave'),
        'd.popov@vlsu.ru'),
    ('Васильев', 'Андрей', 'Игоревич', 'ИБ-124', 2024,
        (SELECT status_id FROM student_status WHERE code = 'active'),
        'a.vasiliev@vlsu.ru'),
    ('Новикова', 'Елена', 'Владимировна', 'ИБ-125', 2024,
        (SELECT status_id FROM student_status WHERE code = 'expelled'),
        'e.novikova@vlsu.ru'),
    ('Федоров', 'Сергей', 'Николаевич', 'ИБ-121', 2022,
        (SELECT status_id FROM student_status WHERE code = 'active'),
        's.fedorov@vlsu.ru'),
    ('Морозова', 'Анна', 'Дмитриевна', 'ИБ-122', 2023,
        (SELECT status_id FROM student_status WHERE code = 'active'),
        'a.morozova@vlsu.ru'),
    ('Волков', 'Павел', 'Анатольевич', 'ИБ-123', 2023,
        (SELECT status_id FROM student_status WHERE code = 'active'),
        'p.volkov@vlsu.ru'),
    ('Лебедева', 'Ольга', 'Викторовна', 'ИБ-124', 2024,
        (SELECT status_id FROM student_status WHERE code = 'academic_leave'),
        'o.lebedevа@vlsu.ru'),
    ('Соколов', 'Максим', 'Сергеевич', 'ИБ-125', 2024,
        (SELECT status_id FROM student_status WHERE code = 'active'),
        'm.sokolov@vlsu.ru');

-- Добавляем больше курсов
INSERT INTO course (title, description, teacher_id, hours_total, hours_lecture, hours_practice, course_type, semester, is_active) VALUES
    ('Программирование на Python', 'Основы программирования на языке Python',
        (SELECT teacher_id FROM teacher WHERE last_name = 'Иванов'),
        144, 72, 72, 'Обязательный', 3, TRUE),
    ('Информационная безопасность', 'Основы защиты информации',
        (SELECT teacher_id FROM teacher WHERE last_name = 'Иванов'),
        108, 54, 54, 'Обязательный', 5, TRUE),
    ('Веб-разработка', 'Создание веб-приложений',
        (SELECT teacher_id FROM teacher WHERE last_name = 'Иванов'),
        72, 36, 36, 'По выбору', 4, TRUE),
    ('Алгоритмы и структуры данных', 'Основные алгоритмы и структуры данных',
        (SELECT teacher_id FROM teacher WHERE last_name = 'Иванов'),
        144, 72, 72, 'Обязательный', 2, TRUE);

-- Зачисляем студентов на курсы
INSERT INTO enrollment (student_id, course_id, enrollment_date, completion_status) 
SELECT s.student_id, c.course_id, '2025-09-01', 'зачислен'
FROM student s, course c
WHERE s.group_name LIKE 'ИБ-12%' 
  AND c.title IN ('Базы данных', 'Программирование на Python', 'Информационная безопасность')
LIMIT 30;

-- Добавляем оценки
INSERT INTO grade (enrollment_id, grade_value, grade_type, assignment_name, graded_at, teacher_id)
SELECT e.enrollment_id, 
       ROUND((RANDOM() * 30 + 70)::numeric, 1), -- Оценка от 70 до 100
       CASE WHEN RANDOM() > 0.5 THEN 'Лабораторная работа' ELSE 'Контрольная работа' END,
       CASE 
           WHEN RANDOM() > 0.7 THEN 'Итоговый экзамен'
           WHEN RANDOM() > 0.4 THEN 'Промежуточный тест'
           ELSE 'ЛР №' || FLOOR(RANDOM() * 5 + 1)::text
       END,
       NOW() - (RANDOM() * INTERVAL '30 days'),
       (SELECT teacher_id FROM teacher WHERE last_name = 'Иванов')
FROM enrollment e
WHERE RANDOM() > 0.3 -- Не всем оценки
LIMIT 25;

-- Проверяем добавленные данные
SELECT 'Статистика студентов:' as " ";
SELECT ss.name as status, COUNT(*) as count
FROM student s
JOIN student_status ss ON s.status_id = ss.status_id
GROUP BY ss.name
ORDER BY COUNT(*) DESC;

SELECT 'Курсы:' as " ";
SELECT title, hours_total, course_type, semester FROM course ORDER BY semester;

SELECT 'Оценки:' as " ";
SELECT COUNT(*) as total_grades, 
       ROUND(AVG(grade_value), 2) as average_grade,
       MIN(grade_value) as min_grade,
       MAX(grade_value) as max_grade
FROM grade;