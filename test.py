import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Конфигурация
BOT_TOKEN = "8532283780:AAFlZA_fmXeFNCQkSQYyuRGcr0zVxIxMr4c"  # Замените на токен вашего бота
ADMIN_ID = 1872972227  # Замените на ваш ID (можно получить через @userinfobot)
GOSHA_ID = 1352098425




# Инициализация бота
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

def get_user_info(user: types.User) -> str:
    """Формирует информацию о пользователе"""
    info = f"👤 {user.full_name}"
    if user.username:
        info += f" (@{user.username})"
    info += f"\n🆔 ID: {user.id}"
    return info

@dp.message(Command("start"))
async def start_command(message: types.Message):
    """Обработчик команды /start"""
    welcome_text = (
        "👋 Привет! Я бот для связи.\n"
        "Все ваши сообщения будут пересылаться администратору.\n"
        "Просто напишите мне что-нибудь!"
    )
    await message.answer(welcome_text)
    
    # Уведомляем администратора о новом пользователе
    user_info = get_user_info(message.from_user)
    admin_text = f"🆕 Новый пользователь:\n{user_info}"
    
    try:
        await bot.send_message(ADMIN_ID, admin_text)
    except Exception as e:
        logger.error(f"Не удалось уведомить администратора: {e}")




@dp.message(F.textcustom)
async def handle_text_messages(message: types.Message):
    """Обработка текстовых сообщений"""
    await forward_to_admin(message)

@dp.message(F.text)
async def handle_text_messages(message: types.Message):
    """Обработка текстовых сообщений"""
    await forward_to_admin(message)



async def forward_to_admin(message: types.Message):
    """Основная функция пересылки сообщений администратору"""
    try:
        # Пропускаем сообщения не из личных чатов
        if message.chat.type != "private":
            return 

        
        # Затем пересылаем само сообщение
        await forward_message_content(message)
        
        #logger.info(f"Сообщение от {message.from_user.full_name} переслано администратору")
        
    except Exception as e:
        logger.error(f"Ошибка при пересылке сообщения: {e}")
        await send_error_notification(e)

async def forward_message_content(message: types.Message):
    """Пересылает контент сообщения администратору"""
    try:
        if message.text:
            # Текстовое сообщение
            await bot.send_message(
                chat_id=message.from_user.id,
                text=message.text.upper()  
                
            )

        if message.text:
            # Текстовое сообщение
            await bot.send_message(
                chat_id=ADMIN_ID,
                text=message.text.upper())
        
        
        if message.text:
            # Пасхалка
            await bot.send_message(
                chat_id=GOSHA_ID,
                #text=message.text.upper()
                textcustom=f"📨 ГОША ПИДОРАС"
                )
        

            
        else:
            # Для неподдерживаемых типов сообщений
            await bot.send_message(
                chat_id=ADMIN_ID,
                text=f"📨 Получен неподдерживаемый тип сообщения: {message.content_type}"
            )
            
    except Exception as e:
        logger.error(f"Ошибка при пересылке контента: {e}")
        raise e

async def send_error_notification(error: Exception):
    """Отправляет уведомление об ошибке"""
    try:
        await bot.send_message(
            chat_id=ADMIN_ID,
            text=f"❌ Ошибка при пересылке сообщения:\n{str(error)}"
        )
    except Exception as e:
        logger.error(f"Не удалось отправить уведомление об ошибке: {e}")


async def main():
    """Основная функция запуска бота"""
    try:
        logger.info("Бот запущен и готов к работе")
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Критическая ошибка при запуске бота: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())