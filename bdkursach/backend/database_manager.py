"""
Менеджер базы данных с CRUD-операциями для СУСК
"""

import psycopg2
from psycopg2 import sql
from typing import Dict, List, Optional


class DatabaseManager:
    """Управление CRUD-операциями с базой данных"""

    def __init__(self, connection_params):
        self.connection_params = connection_params

    def execute_query(self, query, params=None, fetch=False):
        """Выполняет запрос к базе данных"""
        try:
            conn = psycopg2.connect(**self.connection_params)
            cursor = conn.cursor()
            cursor.execute(query, params or ())

            if fetch:
                result = cursor.fetchall()
            else:
                result = None

            conn.commit()
            cursor.close()
            conn.close()

            return result

        except psycopg2.Error as e:
            print(f"Ошибка базы данных: {e}")
            raise

    # ========== CRUD для студентов ==========

    def add_student(self, student_data: Dict) -> int:
        """Добавляет нового студента"""
        query = """
        INSERT INTO student (
            last_name, first_name, patronymic, group_name,
            admission_year, contact_email, contact_phone, address, status_id
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 
            (SELECT status_id FROM student_status WHERE code = 'active'))
        RETURNING student_id;
        """

        params = (
            student_data['last_name'],
            student_data['first_name'],
            student_data.get('patronymic'),
            student_data['group_name'],
            student_data['admission_year'],
            student_data.get('contact_email'),
            student_data.get('contact_phone'),
            student_data.get('address')
        )

        result = self.execute_query(query, params, fetch=True)
        return result[0][0] if result else None

    def get_student(self, student_id: int) -> Optional[Dict]:
        """Получает информацию о студенте по ID"""
        query = """
        SELECT s.*, ss.name as status_name, ss.code as status_code
        FROM student s
        LEFT JOIN student_status ss ON s.status_id = ss.status_id
        WHERE s.student_id = %s;
        """

        result = self.execute_query(query, (student_id,), fetch=True)

        if result:
            columns = ['student_id', 'user_id', 'last_name', 'first_name', 'patronymic',
                       'group_name', 'admission_year', 'contact_email', 'contact_phone',
                       'address', 'status_id', 'status_name', 'status_code']
            return dict(zip(columns, result[0]))

        return None

    def update_student(self, student_id: int, student_data: Dict) -> bool:
        """Обновляет данные студента"""
        set_clauses = []
        params = []

        for key, value in student_data.items():
            if value is not None:
                set_clauses.append(f"{key} = %s")
                params.append(value)

        if not set_clauses:
            return False

        params.append(student_id)

        query = sql.SQL("""
        UPDATE student
        SET {set_clause}
        WHERE student_id = %s;
        """).format(set_clause=sql.SQL(", ").join(map(sql.SQL, set_clauses)))

        self.execute_query(query, params)
        return True

    def delete_student(self, student_id: int) -> bool:
        """Удаляет студента (мягкое удаление - меняет статус)"""
        query = """
        UPDATE student
        SET status_id = (SELECT status_id FROM student_status WHERE code = 'expelled')
        WHERE student_id = %s;
        """

        try:
            self.execute_query(query, (student_id,))
            return True
        except:
            return False

    def delete_student_permanent(self, student_id: int) -> bool:
        """Полностью удаляет студента из базы данных"""
        try:
            print(f"🔄 Попытка удалить студента ID={student_id}...")
            
            # Проверяем, существует ли студент
            student = self.get_student(student_id)
            if not student:
                print(f"❌ Студент ID={student_id} не найден")
                return False
            
            # Используем существующий метод для единого подключения
            conn = psycopg2.connect(**self.connection_params)
            cursor = conn.cursor()
            
            try:
                # Начинаем транзакцию
                cursor.execute("BEGIN")
                
                # Удаляем все оценки студента
                cursor.execute("""
                    DELETE FROM grade 
                    WHERE enrollment_id IN (
                        SELECT enrollment_id FROM enrollment 
                        WHERE student_id = %s
                    )
                """, (student_id,))
                print(f"✓ Удалены оценки студента")
                
                # Удаляем все зачисления студента
                cursor.execute("""
                    DELETE FROM enrollment WHERE student_id = %s
                """, (student_id,))
                print(f"✓ Удалены зачисления студента")
                
                # Удаляем самого студента
                cursor.execute("""
                    DELETE FROM student WHERE student_id = %s
                """, (student_id,))
                print(f"✓ Удален сам студент")
                
                # Подтверждаем транзакцию
                cursor.execute("COMMIT")
                
            except Exception as e:
                cursor.execute("ROLLBACK")
                raise e
                
            finally:
                cursor.close()
                conn.close()
            
        except Exception as e:
            print(f"❌ Ошибка при удалении студента: {e}")
            import traceback
            traceback.print_exc()
            return False
            
        print(f"✅ Студент ID={student_id} ({student.get('last_name')} {student.get('first_name')}) полностью удален")
        return True

    def search_students(self, filters: Dict = None) -> List[Dict]:
        """Ищет студентов по фильтрам"""
        base_query = """
        SELECT s.student_id, s.last_name, s.first_name, s.patronymic,
               s.group_name, s.admission_year, s.contact_email,
               ss.name as status, ss.code as status_code
        FROM student s
        LEFT JOIN student_status ss ON s.status_id = ss.status_id
        WHERE 1=1
        """

        conditions = []
        params = []

        if filters:
            if filters.get('search_name'):
                search_term = f"%{filters['search_name']}%"
                conditions.append("(s.last_name ILIKE %s OR s.first_name ILIKE %s OR s.patronymic ILIKE %s)")
                params.append(search_term)
                params.append(search_term)
                params.append(search_term)

            if filters.get('last_name'):
                conditions.append("s.last_name ILIKE %s")
                params.append(f"%{filters['last_name']}%")

            if filters.get('first_name'):
                conditions.append("s.first_name ILIKE %s")
                params.append(f"%{filters['first_name']}%")

            if filters.get('group_name'):
                conditions.append("s.group_name ILIKE %s")
                params.append(f"%{filters['group_name']}%")

            if filters.get('admission_year'):
                conditions.append("s.admission_year = %s")
                params.append(filters['admission_year'])

            if filters.get('status_code'):
                conditions.append("ss.code = %s")
                params.append(filters['status_code'])

        if conditions:
            query = base_query + " AND " + " AND ".join(conditions)
        else:
            query = base_query

        query += " ORDER BY s.last_name, s.first_name;"

        result = self.execute_query(query, params, fetch=True)

        columns = ['student_id', 'last_name', 'first_name', 'patronymic',
                   'group_name', 'admission_year', 'contact_email',
                   'status', 'status_code']

        return [dict(zip(columns, row)) for row in result]

    # ========== CRUD для курсов ==========

    def get_courses(self, filters: Dict = None) -> List[Dict]:
        """Получает список курсов"""
        base_query = """
        SELECT c.course_id, c.title, c.description, c.teacher_id,
               c.hours_total, c.hours_lecture, c.hours_practice,
               c.course_type, c.semester, c.is_active, c.created_at,
               t.last_name as teacher_last_name, 
               t.first_name as teacher_first_name,
               t.patronymic as teacher_patronymic
        FROM course c
        LEFT JOIN teacher t ON c.teacher_id = t.teacher_id
        WHERE 1=1
        """

        conditions = []
        params = []

        if filters:
            if filters.get('title'):
                conditions.append("c.title ILIKE %s")
                params.append(f"%{filters['title']}%")

            if filters.get('teacher_id'):
                conditions.append("c.teacher_id = %s")
                params.append(filters['teacher_id'])

            if filters.get('course_type'):
                conditions.append("c.course_type = %s")
                params.append(filters['course_type'])

            if filters.get('semester'):
                conditions.append("c.semester = %s")
                params.append(filters['semester'])

            if filters.get('is_active') is not None:
                conditions.append("c.is_active = %s")
                params.append(filters['is_active'])

        if conditions:
            query = base_query + " AND " + " AND ".join(conditions)
        else:
            query = base_query

        query += " ORDER BY c.title;"

        result = self.execute_query(query, params, fetch=True)

        columns = ['course_id', 'title', 'description', 'teacher_id',
                   'hours_total', 'hours_lecture', 'hours_practice',
                   'course_type', 'semester', 'is_active', 'created_at',
                   'teacher_last_name', 'teacher_first_name', 'teacher_patronymic']

        return [dict(zip(columns, row)) for row in result]

    def get_courses_for_teacher(self, teacher_id: int) -> List[Dict]:
        """Получает курсы только для конкретного преподавателя"""
        query = """
        SELECT c.course_id, c.title, c.description, c.teacher_id,
               c.hours_total, c.hours_lecture, c.hours_practice,
               c.course_type, c.semester, c.is_active, c.created_at,
               t.last_name as teacher_last_name, 
               t.first_name as teacher_first_name,
               t.patronymic as teacher_patronymic
        FROM course c
        LEFT JOIN teacher t ON c.teacher_id = t.teacher_id
        WHERE c.teacher_id = %s
        ORDER BY c.title;
        """

        result = self.execute_query(query, (teacher_id,), fetch=True)

        columns = ['course_id', 'title', 'description', 'teacher_id',
                   'hours_total', 'hours_lecture', 'hours_practice',
                   'course_type', 'semester', 'is_active', 'created_at',
                   'teacher_last_name', 'teacher_first_name', 'teacher_patronymic']

        return [dict(zip(columns, row)) for row in result]

    def get_course(self, course_id: int) -> Optional[Dict]:
        """Получает информацию о курсе по ID"""
        query = """
        SELECT c.*, 
               t.last_name as teacher_last_name, 
               t.first_name as teacher_first_name,
               t.patronymic as teacher_patronymic,
               t.department as teacher_department
        FROM course c
        LEFT JOIN teacher t ON c.teacher_id = t.teacher_id
        WHERE c.course_id = %s;
        """

        result = self.execute_query(query, (course_id,), fetch=True)

        if result:
            columns = ['course_id', 'title', 'description', 'teacher_id',
                       'hours_total', 'hours_lecture', 'hours_practice',
                       'course_type', 'semester', 'is_active', 'created_at',
                       'teacher_last_name', 'teacher_first_name',
                       'teacher_patronymic', 'teacher_department']
            return dict(zip(columns, result[0]))

        return None

    def add_course(self, course_data: Dict) -> int:
        """Добавляет новый курс"""
        query = """
        INSERT INTO course (
            title, description, teacher_id, hours_total,
            hours_lecture, hours_practice, course_type, semester, is_active
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING course_id;
        """

        params = (
            course_data['title'],
            course_data.get('description'),
            course_data.get('teacher_id'),
            course_data.get('hours_total', 0),
            course_data.get('hours_lecture', 0),
            course_data.get('hours_practice', 0),
            course_data.get('course_type', 'Обязательный'),
            course_data.get('semester', 1),
            course_data.get('is_active', True)
        )

        result = self.execute_query(query, params, fetch=True)
        return result[0][0] if result else None

    def update_course(self, course_id: int, course_data: Dict) -> bool:
        """Обновляет данные курса"""
        set_clauses = []
        params = []

        for key, value in course_data.items():
            if value is not None:
                set_clauses.append(f"{key} = %s")
                params.append(value)

        if not set_clauses:
            return False

        params.append(course_id)

        query = sql.SQL("""
        UPDATE course
        SET {set_clause}
        WHERE course_id = %s;
        """).format(set_clause=sql.SQL(", ").join(map(sql.SQL, set_clauses)))

        self.execute_query(query, params)
        return True

    def delete_course(self, course_id: int) -> bool:
        """Удаляет курс"""
        query = "DELETE FROM course WHERE course_id = %s;"

        try:
            self.execute_query(query, (course_id,))
            return True
        except:
            return False

    def delete_course_permanent(self, course_id: int) -> bool:
        """Полностью удаляет курс из базы данных"""
        try:
            print(f"🔄 Попытка удалить курс ID={course_id}...")
            
            # Проверяем, существует ли курс
            course = self.get_course(course_id)
            if not course:
                print(f"❌ Курс ID={course_id} не найден")
                return False
            
            # Используем существующий метод для единого подключения
            conn = psycopg2.connect(**self.connection_params)
            cursor = conn.cursor()
            
            try:
                # Начинаем транзакцию
                cursor.execute("BEGIN")
                
                # Удаляем все оценки по курсу
                cursor.execute("""
                    DELETE FROM grade 
                    WHERE enrollment_id IN (
                        SELECT enrollment_id FROM enrollment 
                        WHERE course_id = %s
                    )
                """, (course_id,))
                print(f"✓ Удалены оценки по курсу")
                
                # Удаляем все зачисления на курс
                cursor.execute("""
                    DELETE FROM enrollment WHERE course_id = %s
                """, (course_id,))
                print(f"✓ Удалены зачисления на курс")
                
                # Удаляем сам курс
                cursor.execute("""
                    DELETE FROM course WHERE course_id = %s
                """, (course_id,))
                print(f"✓ Удален сам курс")
                
                # Подтверждаем транзакцию
                cursor.execute("COMMIT")
                
            except Exception as e:
                cursor.execute("ROLLBACK")
                raise e
                
            finally:
                cursor.close()
                conn.close()
            
        except Exception as e:
            print(f"❌ Ошибка при удалении курса: {e}")
            import traceback
            traceback.print_exc()
            return False
            
        print(f"✅ Курс ID={course_id} ('{course.get('title')}') полностью удален")
        return True

    # ========== CRUD для преподавателей ==========

    def get_teachers(self) -> List[Dict]:
        """Получает список всех преподавателей"""
        query = """
        SELECT teacher_id, last_name, first_name, patronymic, department, contact_email
        FROM teacher
        ORDER BY last_name, first_name;
        """

        result = self.execute_query(query, fetch=True)

        columns = ['teacher_id', 'last_name', 'first_name', 'patronymic', 'department', 'contact_email']
        return [dict(zip(columns, row)) for row in result]

    def get_all_active_teachers(self):
        """Получает список активных преподавателей"""
        try:
            query = """
            SELECT t.teacher_id, t.last_name, t.first_name, t.patronymic, t.department
            FROM teacher t
            WHERE t.teacher_id IS NOT NULL
            ORDER BY t.last_name, t.first_name;
            """
            result = self.execute_query(query, fetch=True)
            
            teachers = []
            for row in result:
                teachers.append({
                    'teacher_id': row[0],
                    'last_name': row[1],
                    'first_name': row[2],
                    'patronymic': row[3],
                    'department': row[4]
                })
            return teachers
        except Exception as e:
            print(f"Ошибка при получении преподавателей: {e}")
            return []

    def get_teacher_by_id(self, teacher_id: int) -> Optional[Dict]:
        """Получает информацию о преподавателе по ID"""
        query = """
        SELECT teacher_id, last_name, first_name, patronymic, department, contact_email
        FROM teacher
        WHERE teacher_id = %s;
        """

        result = self.execute_query(query, (teacher_id,), fetch=True)

        if result:
            columns = ['teacher_id', 'last_name', 'first_name', 'patronymic', 'department', 'contact_email']
            return dict(zip(columns, result[0]))

        return None

    def get_teacher_info_by_user_id(self, user_id):
        """Получает информацию о преподавателе по user_id"""
        try:
            query = """
            SELECT t.teacher_id, t.last_name, t.first_name, t.patronymic
            FROM teacher t
            WHERE t.user_id = %s;
            """
            result = self.execute_query(query, (user_id,), fetch=True)
            
            if result and len(result) > 0:
                columns = ['teacher_id', 'last_name', 'first_name', 'patronymic']
                return dict(zip(columns, result[0]))
            return None
        except Exception as e:
            print(f"Ошибка при получении информации о преподавателе: {e}")
            return None

    def add_teacher(self, teacher_data: Dict) -> int:
        """Добавляет нового преподавателя"""
        query = """
        INSERT INTO teacher (
            last_name, first_name, patronymic, department, contact_email
        ) VALUES (%s, %s, %s, %s, %s)
        RETURNING teacher_id;
        """

        params = (
            teacher_data['last_name'],
            teacher_data['first_name'],
            teacher_data.get('patronymic'),
            teacher_data.get('department'),
            teacher_data.get('contact_email')
        )

        result = self.execute_query(query, params, fetch=True)
        return result[0][0] if result else None

    # ========== МЕТОДЫ ДЛЯ ПРАВ ДОСТУПА ==========

    def get_teacher_id_by_user_id(self, user_id: int) -> Optional[int]:
        """Получает teacher_id по user_id"""
        try:
            query = "SELECT teacher_id FROM teacher WHERE user_id = %s;"
            result = self.execute_query(query, (user_id,), fetch=True)
            return result[0][0] if result else None
        except:
            return None

    def get_user_id_by_username(self, username):
        """Получает user_id по имени пользователя"""
        try:
            query = "SELECT user_id FROM \"user\" WHERE username = %s;"
            result = self.execute_query(query, (username,), fetch=True)
            return result[0][0] if result else None
        except Exception as e:
            print(f"Ошибка при получении user_id: {e}")
            return None

    def get_course_teacher_id(self, course_id: int) -> Optional[int]:
        """Получает teacher_id для курса"""
        try:
            query = "SELECT teacher_id FROM course WHERE course_id = %s;"
            result = self.execute_query(query, (course_id,), fetch=True)
            return result[0][0] if result else None
        except:
            return None

    def get_student_by_user_id(self, user_id: int) -> Optional[Dict]:
        """Получает студента по user_id"""
        query = """
        SELECT s.*, ss.name as status_name, ss.code as status_code
        FROM student s
        LEFT JOIN student_status ss ON s.status_id = ss.status_id
        WHERE s.user_id = %s;
        """

        result = self.execute_query(query, (user_id,), fetch=True)

        if result:
            columns = ['student_id', 'user_id', 'last_name', 'first_name', 'patronymic',
                       'group_name', 'admission_year', 'contact_email', 'contact_phone',
                       'address', 'status_id', 'status_name', 'status_code']
            return dict(zip(columns, result[0]))

        return None

    # ========== ДОПОЛНИТЕЛЬНЫЕ МЕТОДЫ ==========

    def get_student_statuses(self) -> List[Dict]:
        """Получает список статусов студентов"""
        query = "SELECT status_id, code, name FROM student_status ORDER BY status_id;"
        result = self.execute_query(query, fetch=True)

        return [{'id': row[0], 'code': row[1], 'name': row[2]}
                for row in result]

    def get_student_statistics(self) -> Dict:
        """Получает статистику по студентам"""
        query = """
        SELECT 
            COUNT(*) as total_students,
            COUNT(CASE WHEN ss.code = 'active' THEN 1 END) as active_students,
            COUNT(CASE WHEN ss.code = 'academic_leave' THEN 1 END) as on_leave,
            COUNT(CASE WHEN ss.code = 'expelled' THEN 1 END) as expelled,
            COUNT(DISTINCT group_name) as total_groups,
            MIN(admission_year) as earliest_year,
            MAX(admission_year) as latest_year
        FROM student s
        LEFT JOIN student_status ss ON s.status_id = ss.status_id;
        """

        result = self.execute_query(query, fetch=True)

        if result:
            columns = ['total_students', 'active_students', 'on_leave',
                       'expelled', 'total_groups', 'earliest_year', 'latest_year']
            return dict(zip(columns, result[0]))

        return {}

    def get_course_statistics(self) -> Dict:
        """Получает статистику по курсам"""
        query = """
        SELECT 
            COUNT(*) as total_courses,
            COUNT(CASE WHEN is_active = TRUE THEN 1 END) as active_courses,
            COUNT(DISTINCT course_type) as course_types,
            COUNT(DISTINCT semester) as semesters,
            AVG(hours_total) as avg_hours
        FROM course;
        """

        result = self.execute_query(query, fetch=True)

        if result:
            columns = ['total_courses', 'active_courses', 'course_types',
                       'semesters', 'avg_hours']
            return dict(zip(columns, result[0]))

        return {}

    # ========== АВТОРИЗАЦИЯ И ПОЛЬЗОВАТЕЛИ ==========

    def authenticate_user(self, username, password_hash):
        """Аутентификация пользователя"""
        try:
            query = """
            SELECT u.user_id, r.name as role_name, u.email
            FROM "user" u
            JOIN role r ON u.role_id = r.role_id
            WHERE u.username = %s AND u.password_hash = %s AND u.is_active = TRUE;
            """

            result = self.execute_query(query, (username, password_hash), fetch=True)

            if result and len(result) > 0:
                return {
                    'user_id': result[0][0],
                    'role_name': result[0][1],
                    'email': result[0][2]
                }
            return None

        except Exception as e:
            print(f"Ошибка при аутентификации: {e}")
            return None

    def get_user_role(self, user_id):
        """Получить роль пользователя"""
        try:
            query = """
            SELECT r.name 
            FROM "user" u
            JOIN role r ON u.role_id = r.role_id
            WHERE u.user_id = %s;
            """

            result = self.execute_query(query, (user_id,), fetch=True)
            return result[0][0] if result and len(result) > 0 else None

        except Exception as e:
            print(f"Ошибка при получении роли: {e}")
            return None

    def get_user_info(self, user_id):
        """Получить информацию о пользователе"""
        try:
            query = """
            SELECT u.username, u.email, r.name as role_name, u.is_active
            FROM "user" u
            JOIN role r ON u.role_id = r.role_id
            WHERE u.user_id = %s;
            """

            result = self.execute_query(query, (user_id,), fetch=True)

            if result and len(result) > 0:
                return {
                    'username': result[0][0],
                    'email': result[0][1],
                    'role_name': result[0][2],
                    'is_active': result[0][3]
                }
            return None

        except Exception as e:
            print(f"Ошибка при получении информации о пользователе: {e}")
            return None

    def get_roles(self):
        """Получить список всех ролей"""
        try:
            query = "SELECT role_id, name, description FROM role ORDER BY role_id;"
            result = self.execute_query(query, fetch=True)

            return [{'id': row[0], 'name': row[1], 'description': row[2]}
                    for row in result]
        except Exception as e:
            print(f"Ошибка при получении ролей: {e}")
            return []

    # ========== НОВЫЕ МЕТОДЫ ДЛЯ СИСТЕМЫ ОЦЕНОК ==========

    def get_students_on_course(self, course_id: int) -> List[Dict]:
        """Получает студентов, зачисленных на курс"""
        query = """
        SELECT s.student_id, s.last_name, s.first_name, s.patronymic, s.group_name,
               e.enrollment_id, e.enrollment_date, e.completion_status
        FROM student s
        JOIN enrollment e ON s.student_id = e.student_id
        WHERE e.course_id = %s AND s.status_id = 
            (SELECT status_id FROM student_status WHERE code = 'active')
        ORDER BY s.last_name, s.first_name;
        """

        result = self.execute_query(query, (course_id,), fetch=True)

        if result:
            return [{
                'student_id': row[0],
                'last_name': row[1],
                'first_name': row[2],
                'patronymic': row[3],
                'group_name': row[4],
                'enrollment_id': row[5],
                'enrollment_date': row[6],
                'completion_status': row[7]
            } for row in result]
        return []

    def get_grades_for_student(self, student_id: int, course_id: int = None) -> List[Dict]:
        """Получает оценки студента"""
        base_query = """
        SELECT g.grade_id, g.grade_value, g.grade_type, g.assignment_name, 
               g.graded_at, g.teacher_id, c.title as course_title,
               t.last_name as teacher_last_name, t.first_name as teacher_first_name
        FROM grade g
        JOIN enrollment e ON g.enrollment_id = e.enrollment_id
        JOIN course c ON e.course_id = c.course_id
        LEFT JOIN teacher t ON g.teacher_id = t.teacher_id
        WHERE e.student_id = %s
        """

        params = [student_id]

        if course_id:
            base_query += " AND e.course_id = %s"
            params.append(course_id)

        base_query += " ORDER BY g.graded_at DESC;"

        result = self.execute_query(base_query, tuple(params), fetch=True)

        if result:
            return [{
                'grade_id': row[0],
                'grade_value': row[1],
                'grade_type': row[2],
                'assignment_name': row[3],
                'graded_at': row[4],
                'teacher_id': row[5],
                'course_title': row[6],
                'teacher_name': f"{row[7]} {row[8]}" if row[7] and row[8] else None
            } for row in result]
        return []

    def add_grade(self, enrollment_id: int, grade_data: Dict) -> int:
        """Добавляет оценку"""
        query = """
        INSERT INTO grade (
            enrollment_id, grade_value, grade_type, assignment_name, graded_at, teacher_id
        ) VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING grade_id;
        """

        params = (
            enrollment_id,
            grade_data['grade_value'],
            grade_data.get('grade_type', 'Экзамен'),
            grade_data.get('assignment_name', ''),
            grade_data.get('graded_at'),
            grade_data.get('teacher_id')
        )

        result = self.execute_query(query, params, fetch=True)
        return result[0][0] if result else None

    def update_grade(self, grade_id: int, grade_data: Dict) -> bool:
        """Обновляет оценку"""
        query = """
        UPDATE grade
        SET grade_value = %s, grade_type = %s, assignment_name = %s
        WHERE grade_id = %s;
        """

        params = (
            grade_data['grade_value'],
            grade_data.get('grade_type', 'Экзамен'),
            grade_data.get('assignment_name', ''),
            grade_id
        )

        try:
            self.execute_query(query, params)
            return True
        except:
            return False

    def delete_grade(self, grade_id: int) -> bool:
        """Удаляет оценку"""
        query = "DELETE FROM grade WHERE grade_id = %s;"

        try:
            self.execute_query(query, (grade_id,))
            return True
        except:
            return False

    def enroll_student_to_course(self, student_id: int, course_id: int) -> int:
        """Зачисляет студента на курс"""
        query = """
        INSERT INTO enrollment (student_id, course_id, enrollment_date, completion_status)
        VALUES (%s, %s, CURRENT_DATE, 'зачислен')
        RETURNING enrollment_id;
        """

        try:
            result = self.execute_query(query, (student_id, course_id), fetch=True)
            return result[0][0] if result else None
        except:
            return None

    def unenroll_student_from_course(self, enrollment_id: int) -> bool:
        """Отчисляет студента с курса"""
        query = """
        DELETE FROM enrollment WHERE enrollment_id = %s;
        """

        try:
            self.execute_query(query, (enrollment_id,))
            print(f"✅ Студент отчислен с курса (enrollment_id={enrollment_id})")
            return True
        except Exception as e:
            print(f"❌ Ошибка при отчислении студента: {e}")
            return False

    def unenroll_student_from_course_by_ids(self, student_id: int, course_id: int) -> bool:
        """Отчисляет студента с курса по student_id и course_id"""
        query = """
        DELETE FROM enrollment WHERE student_id = %s AND course_id = %s;
        """

        try:
            self.execute_query(query, (student_id, course_id))
            print(f"✅ Студент ID={student_id} отчислен с курса ID={course_id}")
            return True
        except Exception as e:
            print(f"❌ Ошибка при отчислении студента: {e}")
            return False

    def get_enrollment_id(self, student_id: int, course_id: int) -> Optional[int]:
        """Получает enrollment_id для связи студент-курс"""
        query = """
        SELECT enrollment_id FROM enrollment
        WHERE student_id = %s AND course_id = %s;
        """

        result = self.execute_query(query, (student_id, course_id), fetch=True)
        return result[0][0] if result else None

    def get_course_average_grade(self, course_id: int) -> Optional[float]:
        """Получает средний балл по курсу"""
        query = """
        SELECT AVG(g.grade_value) as avg_grade
        FROM grade g
        JOIN enrollment e ON g.enrollment_id = e.enrollment_id
        WHERE e.course_id = %s;
        """

        result = self.execute_query(query, (course_id,), fetch=True)
        return result[0][0] if result and result[0][0] else None

    def get_student_average_grade(self, student_id: int) -> Optional[float]:
        """Получает средний балл студента"""
        query = """
        SELECT AVG(g.grade_value) as avg_grade
        FROM grade g
        JOIN enrollment e ON g.enrollment_id = e.enrollment_id
        WHERE e.student_id = %s;
        """

        result = self.execute_query(query, (student_id,), fetch=True)
        return result[0][0] if result and result[0][0] else None

    def get_grade_statistics(self) -> Dict:
        """Получает статистику по оценкам"""
        query = """
        SELECT 
            COUNT(*) as total_grades,
            AVG(grade_value) as avg_grade,
            MIN(grade_value) as min_grade,
            MAX(grade_value) as max_grade,
            COUNT(DISTINCT enrollment_id) as students_with_grades
        FROM grade;
        """

        result = self.execute_query(query, fetch=True)

        if result:
            columns = ['total_grades', 'avg_grade', 'min_grade', 'max_grade', 'students_with_grades']
            stats = dict(zip(columns, result[0]))
            
            # Преобразуем Decimal в float для JSON сериализации
            for key in ['avg_grade', 'min_grade', 'max_grade']:
                if stats[key] is not None:
                    stats[key] = float(stats[key])
                    
            return stats

        return {}