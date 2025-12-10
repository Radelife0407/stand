from datetime import datetime
import asyncio
import json
import os

from aiogram import Bot, Dispatcher, F, types, Router
from aiogram.types import Message, CallbackQuery, BufferedInputFile
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from fastapi import FastAPI
import sqlite3
import random
import uvicorn

import keyboard as kb
import token as bot
from bases.db_init import users_db, tasks_db
from photo import weather
import photo
from API import app, run_server
# from API import taskname, time



router = Router()
bot = Bot(token='7507340522:AAG1CZgpmbGfERBhqVa5gKqhPDYVxd_hgfc')
dp = Dispatcher()

    

def get_user_info(user: types.User) -> str:
    info = f"👤 {user.full_name}"
    if user.username:
        info += f" (@{user.username})"
    info += f"\n🆔 ID: {user.id}"
    return info


@router.message(Command("start"))
async def start_command(message: Message):
    await users_db.update(message.from_user.first_name)
    welcome_text = ("Привет! Я бот-помощник. Используй /help, чтобы увидеть список команд.")
    await message.answer(welcome_text)


@router.message(Command("help"))
async def help_command(message: Message):
    
    text = ('/start - запуск бота\n/help - список команд\n/menu - интерактивное меню\n/weather - погода сегодня')
    await message.answer(text)


@router.message(Command("menu"))
async def menu_command(message: Message):
    text = 'Главное меню:'
    await message.answer(text, reply_markup=kb.main)


class Form(StatesGroup):
    waiting_for_text = State()


@router.message(Command("weather"))
async def echo(message: types.Message, state:FSMContext):
    await state.set_state(Form.waiting_for_text)
    await message.answer('Введите город')
    

@router.message(Form.waiting_for_text)
async def weather_report(message: Message, state: FSMContext):
    photo.user_text=message.text
    await state.clear()
    
    try:
        path = await weather(photo.user_text)
        with open(path, 'rb') as file:
            photo_data = file.read()
        photo_file = BufferedInputFile(photo_data, filename=path)
        
        await message.answer_photo(photo=photo_file, caption=path[8:-4])
    except FileNotFoundError:
        await message.answer("Файл с изображением не найден")


# @router.message(Message(contains=["напомни", "через"]))
# async def handle_bot_mention(message: types.Message):
#     await users_db.update()
#     await message.answer("Ок! Напомню через {time}")


@router.callback_query(F.data == 'get_profile')
async def get_random(callback: CallbackQuery):
    user_info = get_user_info(callback.from_user)
    
    await callback.answer()
    await callback.message.answer(f'{user_info}')


@router.callback_query(F.data == 'get_random')
async def get_random(callback: CallbackQuery):

    num = random.randint(1, 100)
    await callback.answer()
    await callback.message.answer(f'{num}')


@router.callback_query(F.data == 'delete_info')
async def delete_inf(callback: CallbackQuery):
    
    await callback.answer()
    await callback.message.edit_text('Вы точно хотите очистить данные', reply_markup=await kb.delete_info())


@router.callback_query(F.data == 'Yes')
async def Yes_button(callback: CallbackQuery):
    
    await callback.answer()
    await callback.message.edit_text('Данные удалены', await users_db.clear())


@router.callback_query(F.data == 'No')
async def No_button(callback: CallbackQuery):
    
    await callback.answer()
    await callback.message.edit_text('Главное меню:', reply_markup=kb.main)
    

# @router.message(StateFilter(None))
# async def echo_handler(message: Message):
#     await message.answer(f'Ваше сообщение: {message.text}')
    

async def main():
    await users_db.init_db()
    await tasks_db.init_db()
    app.state.users_db = users_db
    app.state.tasks_db = tasks_db
    await run_server()
    dp.include_router(router)
    await dp.start_polling(bot)
    
    

if __name__ == '__main__':
    asyncio.run(main())
    
    

    