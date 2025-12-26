"""
Исправление паролей в базе данных
"""

import hashlib
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def hash_password(password):
    """Хеширование пароля SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def main():
    print("=" * 50)
    print("ИСПРАВЛЕНИЕ ПАРОЛЕЙ В БАЗЕ ДАННЫХ")
    print("=" * 50)
    
    # Хеши правильных паролей
    passwords = {
        'admin123': hash_password('admin123'),
        'teacher123': hash_password('teacher123'),
        'student123': hash_password('student123')
    }
    
    print("Правильные хеши паролей:")
    for pwd, hsh in passwords.items():
        print(f"{pwd}: {hsh[:20]}...")
    
    print("\nSQL-команды для исправления:")
    print("=" * 50)
    
    for username, expected_password in [('admin', 'admin123'), 
                                        ('teacher1', 'teacher123'),
                                        ('student1', 'student123')]:
        password_hash = passwords[expected_password]
        print(f"-- {username}")
        print(f"UPDATE \"user\" SET password_hash = '{password_hash}' WHERE username = '{username}';")
        print()
    
    print("\nИли выполните этот полный SQL в pgAdmin:")
    print("=" * 50)
    print("""
-- Исправление всех паролей
UPDATE "user" 
SET password_hash = '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9'
WHERE username = 'admin';

UPDATE "user" 
SET password_hash = 'd0e6d505d770e1c7ccc6c0d5649d4a0a1c71cffc3bdea9f1a49d3c97d5fcb5b9'
WHERE username = 'teacher1';

UPDATE "user" 
SET password_hash = 'ef797c8118f02dfb649607dd5d3f8c7623048c9c063d532cc95c5ed7a898a64f'
WHERE username = 'student1';

-- Проверка
SELECT username, LEFT(password_hash, 10) as hash_start FROM "user";
""")

if __name__ == "__main__":
    main()
