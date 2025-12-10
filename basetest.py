import sqlite3
import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from datetime import datetime

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = "8532283780:AAFlZA_fmXeFNCQkSQYyuRGcr0zVxIxMr4c"
ADMIN_ID = 1872972227

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Класс для работы с базой данных
class Database:
    def __init__(self, db_path='bot_database.db'):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Инициализация базы данных и создание таблиц"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                message_count INTEGER DEFAULT 0,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица сообщений
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                message_type TEXT,
                content TEXT,
                file_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # Таблица для статистики
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE DEFAULT CURRENT_DATE,
                messages_count INTEGER DEFAULT 0,
                users_count INTEGER DEFAULT 0
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("База данных инициализирована")
    
    def add_user(self, user_id: int, username: str, full_name: str):
        """Добавление или обновление пользователя"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO users 
            (user_id, username, full_name, last_activity) 
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ''', (user_id, username, full_name))
        
        conn.commit()
        conn.close()
    
    def add_message(self, user_id: int, message_type: str, content: str = None, file_id: str = None):
        """Добавление сообщения в базу"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO messages (user_id, message_type, content, file_id)
            VALUES (?, ?, ?, ?)
        ''', (user_id, message_type, content, file_id))
        
        # Обновляем счетчик сообщений пользователя
        cursor.execute('''
            UPDATE users 
            SET message_count = message_count + 1, 
                last_activity = CURRENT_TIMESTAMP 
            WHERE user_id = ?
        ''', (user_id,))
        
        conn.commit()
        conn.close()
    
    def get_user_stats(self, user_id: int):
        """Получение статистики пользователя"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT message_count, last_activity 
            FROM users WHERE user_id = ?
        ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        return result
    
    def get_all_users(self):
        """Получение списка всех пользователей"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT user_id, username, full_name, message_count, last_activity 
            FROM users ORDER BY message_count DESC
        ''')
        
        users = cursor.fetchall()
        conn.close()
        return users
    
    def get_daily_stats(self):
        """Статистика за сегодня"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) FROM messages 
            WHERE DATE(created_at) = DATE('now')
        ''')
        today_messages = cursor.fetchone()[0]
        
        cursor.execute('''
            SELECT COUNT(DISTINCT user_id) FROM messages 
            WHERE DATE(created_at) = DATE('now')
        ''')
        today_users = cursor.fetchone()[0]
        
        conn.close()
        return today_messages, today_users

# Инициализация базы данных
db = Database()

# Обработчики бота
@dp.message(Command("start"))
async def start_command(message: types.Message):
    """Обработчик команды /start"""
    # Сохраняем пользователя в базу
    db.add_user(
        user_id=message.from_user.id,
        username=message.from_user.username,
        full_name=message.from_user.full_name
    )
    
    welcome_text = (
        "👋 Привет! Я бот для связи с администратором.\n"
        "Все ваши сообщения будут пересылаться.\n\n"
        "📊 Используйте /stats для вашей статистики"
    )
    await message.answer(welcome_text)
    
    # Уведомляем администратора
    user_info = f"🆕 Новый пользователь:\n👤 {message.from_user.full_name}\n🆔 {message.from_user.id}"
    if message.from_user.username:
        user_info += f"\n📱 @{message.from_user.username}"
    
    await bot.send_message(ADMIN_ID, user_info)

@dp.message(Command("stats"))
async def stats_command(message: types.Message):
    """Показывает статистику пользователя"""
    user_stats = db.get_user_stats(message.from_user.id)
    
    if user_stats:
        message_count, last_activity = user_stats
        stats_text = (
            f"📊 Ваша статистика:\n\n"
            f"💬 Сообщений отправлено: {message_count}\n"
            f"🕐 Последняя активность: {last_activity}"
        )
    else:
        stats_text = "Статистика не найдена. Отправьте сначала сообщение."
    
    await message.answer(stats_text)

@dp.message(Command("admin_stats"))
async def admin_stats_command(message: types.Message):
    """Статистика для администратора"""
    if message.from_user.id != ADMIN_ID:
        await message.answer("⛔ У вас нет прав для этой команды.")
        return
    
    users = db.get_all_users()
    today_messages, today_users = db.get_daily_stats()
    
    stats_text = (
        f"📊 Статистика бота:\n\n"
        f"👥 Всего пользователей: {len(users)}\n"
        f"📨 Сообщений сегодня: {today_messages}\n"
        f"👤 Активных сегодня: {today_users}\n\n"
        f"🏆 Топ-5 пользователей:\n"
    )
    
    for i, user in enumerate(users[:5], 1):
        user_id, username, full_name, msg_count, last_active = user
        username_display = f"@{username}" if username else "без username"
        stats_text += f"{i}. {full_name} ({username_display}): {msg_count} сообщ.\n"
    
    await message.answer(stats_text)

@dp.message()
async def handle_all_messages(message: types.Message):
    """Обработка всех сообщений"""
    try:
        # Сохраняем пользователя
        db.add_user(
            user_id=message.from_user.id,
            username=message.from_user.username,
            full_name=message.from_user.full_name
        )
        
        # Сохраняем сообщение в базу
        content = message.text or message.caption or ""
        file_id = None
        
        if message.photo:
            file_id = message.photo[-1].file_id
        elif message.video:
            file_id = message.video.file_id
        elif message.document:
            file_id = message.document.file_id
        
        db.add_message(
            user_id=message.from_user.id,
            message_type=message.content_type,
            content=content,
            file_id=file_id
        )
        
        # Пересылаем администратору
        await forward_to_admin(message)
        
    except Exception as e:
        logger.error(f"Ошибка обработки сообщения: {e}")

async def forward_to_admin(message: types.Message):
    """Пересылка сообщения администратору"""
    user_info = f"👤 {message.from_user.full_name} (ID: {message.from_user.id})"
    if message.from_user.username:
        user_info += f" @{message.from_user.username}"
    
    # Статистика пользователя
    user_stats = db.get_user_stats(message.from_user.id)
    if user_stats:
        message_count, last_activity = user_stats
        user_info += f"\n📊 Сообщений: {message_count}"
    
    await bot.send_message(ADMIN_ID, user_info)
    
    # Пересылаем контент
    if message.text:
        await bot.send_message(ADMIN_ID, f"💬 {message.text}")
    elif message.photo:
        await bot.send_photo(ADMIN_ID, message.photo[-1].file_id, 
                           caption=message.caption or "")
    elif message.video:
        await bot.send_video(ADMIN_ID, message.video.file_id,
                           caption=message.caption or "")
    # ... добавьте другие типы сообщений

async def main():
    logger.info("Бот запущен с базой данных SQLite")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())