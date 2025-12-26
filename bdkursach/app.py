"""
Главный файл приложения СУСК
Запуск: python app.py
"""

import sys
import os
import hashlib

# Добавляем пути для импортов
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    """Основная функция запуска приложения"""
    print("=" * 60)
    print("СИСТЕМА УЧЕТА СТУДЕНТОВ И КУРСОВ (СУСК)")
    print("Владимирский государственный университет")
    print("Кафедра информатики и защиты информации")
    print("Группа: ИБ-123, Студент: Николаев А.Д.")
    print("=" * 60)
    
    # Проверяем наличие необходимых файлов
    required_files = [
        'backend/database_manager.py',
        'frontend/main_window.py'
    ]
    
    for file in required_files:
        if not os.path.exists(file):
            print(f"❌ Ошибка: Отсутствует файл {file}")
            return
    
    try:
        # Проверяем наличие файла авторизации
        login_file = 'frontend/login_window.py'
        if os.path.exists(login_file):
            print("✅ Найден модуль авторизации")
            
            # Импортируем окно авторизации
            from frontend.login_window import LoginWindow
            
            def on_login_success(user_id, username, role):
                """Действие после успешного входа"""
                print(f"✅ Авторизация успешна: {username} (ID: {user_id}, Роль: {role})")
                
                # Запускаем главное окно
                from frontend.main_window import main as run_main_window
                run_main_window(user_id, username, role)
            
            # Запускаем окно авторизации
            print("🚀 Запуск окна авторизации...")
            login_app = LoginWindow(on_login_success)
            login_app.run()
            
        else:
            # Если файла авторизации нет, запускаем в тестовом режиме
            print("⚠️  Модуль авторизации не найден")
            print("🚀 Запуск в режиме тестового пользователя...")
            
            from frontend.main_window import main as run_main_window
            # Тестовые пользователи:
            # 1. admin / password123
            # 2. teacher_ivanov / password123  
            # 3. student_petrov / password123
            run_main_window(user_id=1, username='admin', role='admin')
        
    except ImportError as e:
        print(f"❌ Ошибка импорта: {e}")
        print("\nУбедитесь, что все необходимые библиотеки установлены:")
        print("pip install psycopg2-binary")
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()