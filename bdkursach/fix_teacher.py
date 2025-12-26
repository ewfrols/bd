"""
Скрипт для исправления проблемы с преподавателем
"""

import psycopg2

def fix_teacher_issue():
    """Исправляет отсутствие преподавателя в базе"""
    try:
        # Подключаемся к базе
        conn = psycopg2.connect(
            host='localhost',
            port='5432',
            database='student_course_db',
            user='postgres',
            password='hyhyhyjujuju'  # Замените на ваш пароль
        )
        cursor = conn.cursor()
        
        print("🔍 Проверяем пользователей...")
        
        # 1. Проверяем пользователей
        cursor.execute("""
            SELECT u.user_id, u.username, r.name as role 
            FROM "user" u 
            JOIN role r ON u.role_id = r.role_id 
            ORDER BY u.user_id;
        """)
        users = cursor.fetchall()
        print("📋 Пользователи в системе:")
        for user in users:
            print(f"  ID: {user[0]}, Логин: {user[1]}, Роль: {user[2]}")
        
        # 2. Проверяем преподавателей
        cursor.execute("SELECT * FROM teacher;")
        teachers = cursor.fetchall()
        print(f"\n👨‍🏫 Преподаватели в системе: {len(teachers)}")
        for teacher in teachers:
            print(f"  ID: {teacher[0]}, Фамилия: {teacher[2]}, User ID: {teacher[1]}")
        
        # 3. Находим teacher_ivanov
        cursor.execute("SELECT user_id FROM \"user\" WHERE username = 'teacher_ivanov';")
        teacher_user = cursor.fetchone()
        
        if teacher_user:
            teacher_user_id = teacher_user[0]
            print(f"\n✅ Найден teacher_ivanov, user_id: {teacher_user_id}")
            
            # Проверяем, есть ли он в таблице teacher
            cursor.execute("SELECT teacher_id FROM teacher WHERE user_id = %s;", (teacher_user_id,))
            existing_teacher = cursor.fetchone()
            
            if not existing_teacher:
                print("⚠️  teacher_ivanov не найден в таблице teacher. Добавляем...")
                
                cursor.execute("""
                    INSERT INTO teacher (user_id, last_name, first_name, patronymic, department, contact_email)
                    VALUES (%s, 'Иванов', 'Петр', 'Сергеевич', 'Кафедра информатики и ЗИ', 'p.ivanov@vlsu.ru')
                    RETURNING teacher_id;
                """, (teacher_user_id,))
                
                new_teacher_id = cursor.fetchone()[0]
                conn.commit()
                print(f"✅ Добавлен преподаватель с ID: {new_teacher_id}")
            else:
                print(f"✅ Преподаватель уже существует с ID: {existing_teacher[0]}")
        else:
            print("❌ teacher_ivanov не найден в таблице user")
            
        # 4. Проверяем результат
        cursor.execute("""
            SELECT t.teacher_id, t.last_name, t.first_name, u.username 
            FROM teacher t 
            JOIN "user" u ON t.user_id = u.user_id;
        """)
        result = cursor.fetchall()
        print("\n📊 Итоговый список преподавателей:")
        for row in result:
            print(f"  ID: {row[0]}, ФИО: {row[1]} {row[2]}, Логин: {row[3]}")
        
        cursor.close()
        conn.close()
        
        print("\n🎉 Проверка завершена!")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    print("🔧 Исправление проблемы с преподавателем...")
    fix_teacher_issue()
    
    input("\nНажмите Enter для выхода...")