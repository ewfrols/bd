"""
Тестовый скрипт для проверки работы СУСК
"""

from backend.database import Database

def test_database():
    """Тест подключения к базе данных"""
    print("=" * 50)
    print("Тест базы данных СУСК")
    print("=" * 50)
    
    # Используй простой пароль без русских букв
    db = Database(password="hyhyhyjujuju")  # Замени на свой пароль
    
    if db.connect():
        print("✅ База данных подключена")
        
        # Тест получения студентов
        students = db.get_all_students()
        print(f"📋 Студентов в базе: {len(students)}")
        
        for student in students:
            print(f"  - {student[1]} {student[2]} {student[3]}, группа: {student[4]}")
        
        # Тест статистики
        stats = db.get_statistics()
        print(f"\n📊 Статистика: {stats}")
        
        db.disconnect()
    else:
        print("❌ Не удалось подключиться к базе данных")

if __name__ == "__main__":
    test_database()