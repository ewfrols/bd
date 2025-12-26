import hashlib

def hash_password(password):
    """Хеширование пароля SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

# Проверяем
passwords = ['admin123', 'teacher123', 'student123']

print("Проверка хешей:")
for pwd in passwords:
    hsh = hash_password(pwd)
    print(f"{pwd}: {hsh}")
    print(f"Длина: {len(hsh)} символов")
    print()