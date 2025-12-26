"""
Модуль для работы с базой данных СУСК
"""

import psycopg2
from psycopg2 import sql, OperationalError
from typing import List, Tuple, Optional, Dict, Any

class Database:
    """Класс для работы с базой данных PostgreSQL"""
    
    def __init__(self, host: str = "localhost", port: str = "5432", 
                 database: str = "student_course_db", 
                 user: str = "postgres", password: str = ""):
        self.connection_params = {
            "host": host,
            "port": port,
            "database": database,
            "user": user,
            "password": password
        }
        self.connection = None
        
    def connect(self) -> bool:
        """Подключение к базе данных"""
        try:
            self.connection = psycopg2.connect(**self.connection_params)
            print(f"✅ Подключение к БД {self.connection_params['database']} успешно!")
            return True
        except OperationalError as e:
            print(f"❌ Ошибка подключения: {e}")
            return False
    
    def disconnect(self):
        """Отключение от базы данных"""
        if self.connection:
            self.connection.close()
            print("✅ Соединение с БД закрыто")
    
    def execute_query(self, query: str, params: tuple = None) -> List[Tuple]:
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            
            if query.strip().upper().startswith(('SELECT', 'SHOW', 'DESCRIBE', 'EXPLAIN')):
                result = cursor.fetchall()
            else:
                self.connection.commit()
                result = []
            
            cursor.close()
            return result
            
        except Exception as e:
            print(f"❌ Ошибка выполнения запроса: {e}")
            self.connection.rollback()
            return []
    
    def get_all_students(self) -> List[Tuple]:
        """Получение списка всех студентов"""
        query = """
        SELECT s.student_id, s.last_name, s.first_name, s.patronymic, 
               s.group_name, s.admission_year, ss.name as status
        FROM student s
        LEFT JOIN student_status ss ON s.status_id = ss.status_id
        ORDER BY s.last_name, s.first_name
        """
        return self.execute_query(query)
    
    def get_all_courses(self) -> List[Tuple]:
        """Получение списка всех курсов"""
        query = """
        SELECT c.course_id, c.title, t.last_name || ' ' || t.first_name as teacher,
               c.hours_total, c.course_type, c.semester, c.is_active
        FROM course c
        LEFT JOIN teacher t ON c.teacher_id = t.teacher_id
        ORDER BY c.title
        """
        return self.execute_query(query)
    
    def get_statistics(self) -> Dict[str, int]:
        """Получение статистики системы"""
        stats_query = """
        SELECT 'Пользователи' as category, COUNT(*) FROM "user"
        UNION ALL SELECT 'Студенты', COUNT(*) FROM student
        UNION ALL SELECT 'Преподаватели', COUNT(*) FROM teacher
        UNION ALL SELECT 'Курсы', COUNT(*) FROM course
        UNION ALL SELECT 'Зачисления', COUNT(*) FROM enrollment
        UNION ALL SELECT 'Оценки', COUNT(*) FROM grade
        ORDER BY category
        """
        
        stats = self.execute_query(stats_query)
        return {category: count for category, count in stats}

if __name__ == "__main__":
    db = Database(password="hyhyhyjujuju")
    
    if db.connect():
        print("\n📊 Тестирование методов БД:")
        
        students = db.get_all_students()
        print(f"1. Найдено студентов: {len(students)}")
        
        courses = db.get_all_courses()
        print(f"2. Найдено курсов: {len(courses)}")
        
        stats = db.get_statistics()
        print(f"3. Статистика: {stats}")
        
        db.disconnect()