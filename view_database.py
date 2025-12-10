import sqlite3
from datetime import datetime

def view_database():
    conn = sqlite3.connect('bot_database.db')
    cursor = conn.cursor()
    
    print("=" * 50)
    print("📊 ПРОСМОТР БАЗЫ ДАННЫХ БОТА")
    print("=" * 50)
    
    # 1. Информация о таблицах
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print("\n📋 ТАБЛИЦЫ В БАЗЕ:")
    for table in tables:
        print(f"  - {table[0]}")
    
    # 2. Статистика
    print(f"\n📊 ОБЩАЯ СТАТИСТИКА:")
    
    # Количество пользователей
    cursor.execute("SELECT COUNT(*) FROM users")
    users_count = cursor.fetchone()[0]
    print(f"  👥 Пользователей: {users_count}")
    
    # Количество сообщений
    cursor.execute("SELECT COUNT(*) FROM messages")
    messages_count = cursor.fetchone()[0]
    print(f"  💬 Сообщений: {messages_count}")
    
    # 3. Последние пользователи
    print(f"\n👤 ПОСЛЕДНИЕ ПОЛЬЗОВАТЕЛИ:")
    cursor.execute('''
        SELECT user_id, username, full_name, message_count, last_activity 
        FROM users 
        ORDER BY last_activity DESC 
        LIMIT 5
    ''')
    recent_users = cursor.fetchall()
    
    for user in recent_users:
        user_id, username, full_name, msg_count, last_active = user
        username_display = f"@{username}" if username else "без username"
        print(f"  ├─ {full_name} ({username_display})")
        print(f"  │  ID: {user_id}, Сообщений: {msg_count}")
        print(f"  │  Активность: {last_active}")
        print(f"  └─" + "─" * 30)
    
    # 4. Последние сообщения
    print(f"\n💬 ПОСЛЕДНИЕ СООБЩЕНИЯ:")
    cursor.execute('''
        SELECT m.id, u.full_name, m.message_type, m.content, m.created_at 
        FROM messages m 
        JOIN users u ON m.user_id = u.user_id 
        ORDER BY m.id DESC 
        LIMIT 10
    ''')
    recent_messages = cursor.fetchall()
    
    for msg in recent_messages:
        msg_id, full_name, msg_type, content, created_at = msg
        content_preview = content[:50] + "..." if content and len(content) > 50 else content
        print(f"  ├─ #{msg_id} от {full_name}")
        print(f"  │  Тип: {msg_type}, Время: {created_at}")
        print(f"  │  Содержимое: {content_preview}")
        print(f"  └─" + "─" * 30)
    
    # 5. Топ активных пользователей
    print(f"\n🏆 ТОП АКТИВНЫХ ПОЛЬЗОВАТЕЛЕЙ:")
    cursor.execute('''
        SELECT full_name, username, message_count, last_activity 
        FROM users 
        ORDER BY message_count DESC 
        LIMIT 5
    ''')
    top_users = cursor.fetchall()
    
    for i, user in enumerate(top_users, 1):
        full_name, username, msg_count, last_active = user
        username_display = f"@{username}" if username else "без username"
        print(f"  {i}. {full_name} ({username_display}) - {msg_count} сообщ.")
    
    conn.close()

if __name__ == "__main__":
    view_database()