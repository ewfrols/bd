import psycopg2

try:
    conn = psycopg2.connect(
        database='postgres',
        user='postgres',
        password='hyhyhyjujuju'
    )
    print('✅ Подключение к PostgreSQL успешно!')
    
    # Проверим базы данных
    cursor = conn.cursor()
    cursor.execute("SELECT datname FROM pg_database;")
    databases = cursor.fetchall()
    
    print('\n📊 Список баз данных:')
    for db in databases:
        print(f'  - {db[0]}')
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f'❌ Ошибка подключения: {e}')