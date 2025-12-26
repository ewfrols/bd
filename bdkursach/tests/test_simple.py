import psycopg2

try:
    conn = psycopg2.connect(
        host="localhost",
        port="5432",
        database="student_course_0",
        user="postgres",
        password="hyhyhyjujuju"
    )
    print("✅ Подключение успешно!")
    conn.close()
except Exception as e:
    print(f"❌ Ошибка: {e}")