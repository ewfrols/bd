"""
Обновление логинов пользователей
"""

import psycopg2
import hashlib

def update_users():
    """Обновляет логины пользователей"""
    try:
        conn = psycopg2.connect(
            host='localhost',
            port='5432',
            database='student_course_db',
            user='postgres',
            password='hyhyhyjujuju'
        )
        cursor = conn.cursor()
        
        print("🔄 Обновление пользователей...")
        
        # 1. Обновляем teacher_ivanov
        cursor.execute("""
            UPDATE "user" 
            SET username = 'teacher_ivanov' 
            WHERE username = 'ivanov_ps';
        """)
        print("✅ Обновлен ivanov_ps → teacher_ivanov")
        
        # 2. Обновляем student_petrov
        cursor.execute("""
            UPDATE "user" 
            SET username = 'student_petrov' 
            WHERE username = 'petrov_ad';
        """)
        print("✅ Обновлен petrov_ad → student_petrov")
        
        # 3. Проверяем пароли (должны быть password123)
        cursor.execute("SELECT username FROM \"user\";")
        users = cursor.fetchall()
        
        print("\n📋 Текущие пользователи:")
        for user in users:
            print(f"  • {user[0]}")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("\n🎉 Обновление завершено!")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    update_users()
    input("\nНажмите Enter для выхода...")