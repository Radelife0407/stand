from aiogram.types import InlineKeyboardMarkup, KeyboardButton,ReplyKeyboardMarkup,InlineKeyboardButton,CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from random import random
import main as rd
from aiogram import Router, F

router_keyboard=Router()

main = InlineKeyboardMarkup(  
    inline_keyboard=[
        [InlineKeyboardButton(text="Мой профиль", callback_data='get_profile')],
        [InlineKeyboardButton(text="Случайное число", callback_data='get_random')],
        [InlineKeyboardButton(text="Сброс данных", callback_data='delete_info')]
    ]
    
)

answers = ['Yes','No']
async def delete_info():
    keyboard = InlineKeyboardBuilder()
    for answer in answers:
        keyboard.add(InlineKeyboardButton(text=answer, callback_data=f'{answer}'))
    return keyboard.adjust(2).as_markup()

@router_keyboard.callback_query(F.data == 'clear_my_data')
async def get_random(callback: CallbackQuery):
    keyboard=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Мой профиль", callback_data='get_profile'),
        InlineKeyboardButton(text="Случайное число", callback_data='get_random'),
        InlineKeyboardButton(text="Сбросить данные", callback_data='clear_my_data')],
        [InlineKeyboardButton(text="Да", callback_data='yes')],[InlineKeyboardButton(text="Нет", callback_data='no')]

    ]
        
    )




     