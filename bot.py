import os
import asyncio
import logging

from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.client.session.aiohttp import AiohttpSession

# ==================== НАСТРОЙКИ ====================
BOT_TOKEN = os.getenv("BOT_TOKEN")  # токен берём из переменной окружения
SUPPORT_URL = "https://t.me/help9933"

# ВАШ ПРОКСИ (socks5)
PROXY_URL = "socks5://s28.bopen.bond:443"

# ==================== ДАННЫЕ ====================

WELCOME_TEXT = (
    "👋 Добро пожаловать в <b>Gorniy shop</b>!\n\n"
    "У нас лучший пластилин для творчества — от классического до профессионального.\n"
    "Выберите город, чтобы посмотреть доступные позиции, или загляните в раздел обмена.\n\n"
    "По любым вопросам — наша техподдержка всегда на связи 💬"
)

CITIES = {
    "moscow": "Москва",
    "spb": "Санкт-Петербург",
    "novosibirsk": "Новосибирск",
    "ekaterinburg": "Екатеринбург",
    "orel": "Орёл",
    "kazan": "Казань",
    "nizhny": "Нижний Новгород",
    "chelyabinsk": "Челябинск",
    "samara": "Самара",
    "omsk": "Омск",
    "rostov": "Ростов-на-Дону",
    "ufa": "Уфа",
    "krasnoyarsk": "Красноярск",
    "perm": "Пермь",
    "voronezh": "Воронеж",
    "volgograd": "Волгоград",
    "krasnodar": "Краснодар",
    "minsk": "Минск",
    "lugansk": "Луганск",
}

POSITIONS = {
    "1": "позиц1",
    "2": "позиц2",
    "3": "позиц3",
    "4": "позиц4",
    "5": "позиц5",
}

# ==================== КЛАВИАТУРЫ ====================

def main_menu_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="🏙 Доступные города", callback_data="menu:cities")
    kb.button(text="🔄 Обмен", callback_data="menu:exchange")
    kb.button(text="🛠 Техподдержка", url=SUPPORT_URL)
    kb.adjust(1)
    return kb.as_markup()


def cities_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for code, name in CITIES.items():
        kb.button(text=name, callback_data=f"city:{code}")
    kb.button(text="⬅️ В главное меню", callback_data="menu:main")
    kb.adjust(2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1)
    return kb.as_markup()


def city_positions_kb(city_code: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for pos_code, pos_name in POSITIONS.items():
        kb.button(text=pos_name, callback_data=f"item:{city_code}:{pos_code}")
    kb.button(text="⬅️ Назад", callback_data="menu:cities")
    kb.button(text="🏠 В главное меню", callback_data="menu:main")
    kb.adjust(1, 1, 1, 1, 1, 2)
    return kb.as_markup()


def back_to_main_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="🏠 В главное меню", callback_data="menu:main")
    return kb.as_markup()


# ==================== РОУТЕР ====================
router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(WELCOME_TEXT, reply_markup=main_menu_kb(), parse_mode="HTML")

@router.callback_query(F.data == "menu:main")
async def cb_main(call: CallbackQuery):
    await call.message.edit_text(
        WELCOME_TEXT, reply_markup=main_menu_kb(), parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(F.data == "menu:cities")
async def cb_cities(call: CallbackQuery):
    await call.message.edit_text(
        "🏙 <b>Выберите город:</b>", reply_markup=cities_kb(), parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(F.data == "menu:exchange")
async def cb_exchange(call: CallbackQuery):
    await call.message.edit_text(
        "🔄 <b>Раздел обмена</b>\n\nСкоро здесь появится возможность обмена и трейда пластилином. Следите за обновлениями!",
        reply_markup=back_to_main_kb(),
        parse_mode="HTML",
    )
    await call.answer()

@router.callback_query(F.data.startswith("city:"))
async def cb_city(call: CallbackQuery):
    city_code = call.data.split(":", 1)[1]
    city_name = CITIES.get(city_code)
    if not city_name:
        await call.answer("Город не найден", show_alert=True)
        return

    await call.message.edit_text(
        f"🏙 <b>{city_name}</b>\n\nДоступные позиции:",
        reply_markup=city_positions_kb(city_code),
        parse_mode="HTML",
    )
    await call.answer()

@router.callback_query(F.data.startswith("item:"))
async def cb_item(call: CallbackQuery):
    try:
        _, city_code, pos_code = call.data.split(":")
    except ValueError:
        await call.answer("Ошибка данных", show_alert=True)
        return

    city_name = CITIES.get(city_code, "—")
    pos_name = POSITIONS.get(pos_code, "—")

    await call.message.edit_text(
        f"📦 <b>Товар: {pos_name}</b>\n"
        f"🏙 Город: {city_name}\n\n"
        "Товар скоро появится в наличии. Следите за обновлениями!",
        reply_markup=back_to_main_kb(),
        parse_mode="HTML",
    )
    await call.answer()

@router.callback_query()
async def cb_unknown(call: CallbackQuery):
    await call.answer("Неизвестная команда", show_alert=False)


# ==================== ЗАПУСК ====================
async def main():
    logging.basicConfig(level=logging.INFO)
    if not BOT_TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN в переменных окружения!")

    # Подключаем прокси
    session = AiohttpSession(proxy=PROXY_URL)
    bot = Bot(token=BOT_TOKEN, session=session)
    dp = Dispatcher()
    dp.include_router(router)

    print("✅ Бот Gorniy shop запущен (через прокси)")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())