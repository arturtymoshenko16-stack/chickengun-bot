import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

# ==== НАСТРОЙКИ ====
# Токен берётся из переменной окружения BOT_TOKEN (задаётся на хостинге, в Railway это Variables).
# Локально для теста можно временно раскомментировать строку ниже и вставить токен вручную.
BOT_TOKEN = os.environ.get("BOT_TOKEN")
# BOT_TOKEN = "8690486876:AAG6Nr909rFdIzzF5Zefd73dGFV83BhFbzk"

if not BOT_TOKEN:
    raise RuntimeError("Не найден BOT_TOKEN. Задай переменную окружения BOT_TOKEN.")

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ==== СЧЁТЧИК СЕРВЕРОВ ====
# Пока хранится в памяти (обнулится при перезапуске бота).
# Для постоянного хранения замени на файл/базу данных.
SERVER_PREFIX = "Chickens"
server_counter = 0

# ==== БАЗА ПОСТРОЕК ====
# Формат: "категория": {"название": "текст постройки"}
BUILDS = {
    "assault": {
        "title": "🔫 Штурмовые",
        "items": {
            "AK-47 build": (
                "AK-47\n"
                "• Приклад: усиленный (урон)\n"
                "• Прицел: коллиматор\n"
                "• Магазин: расширенный\n"
                "• Дуло: компенсатор отдачи\n"
                "Подходит для средней дистанции, агрессивная игра."
            ),
            "M4A1 build": (
                "M4A1\n"
                "• Приклад: скорострельность\n"
                "• Прицел: голографический\n"
                "• Магазин: скорость перезарядки\n"
                "• Рукоятка: контроль отдачи\n"
                "Универсальный билд для City / Gang War."
            ),
        },
    },
    "sniper": {
        "title": "🎯 Снайперские",
        "items": {
            "AWM build": (
                "AWM\n"
                "• Прицел: 6x-8x\n"
                "• Приклад: стабилизация\n"
                "• Дуло: глушитель\n"
                "Для дальних дистанций и засад."
            ),
            "Dragunov build": (
                "СВД\n"
                "• Прицел: 4x\n"
                "• Магазин: увеличенный\n"
                "• Рукоятка: скорость прицеливания\n"
                "Полу-универсальный снайперский билд, подходит для мид-рейнджа."
            ),
        },
    },
    "shotgun": {
        "title": "💥 Дробовики",
        "items": {
            "AA-12 build": (
                "AA-12\n"
                "• Магазин: барабанный\n"
                "• Дуло: разброс уменьшен\n"
                "• Приклад: скорость передвижения\n"
                "Ближний бой, рашевая тактика."
            ),
        },
    },
    "gangwar": {
        "title": "⚔️ Для Gang War",
        "items": {
            "Универсальный сет": (
                "Рекомендация для Gang War:\n"
                "• Основное: M4A1 (см. штурмовые билды)\n"
                "• Вторичное: пистолет с глушителем\n"
                "• Граната: дымовая для отступления\n"
                "• Перк: ускоренная перезарядка"
            ),
        },
    },
}


def main_menu_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for key, cat in BUILDS.items():
        kb.button(text=cat["title"], callback_data=f"cat:{key}")
    kb.button(text="🖥 Создать сервер", callback_data="create_server")
    kb.adjust(2)
    return kb.as_markup()


def items_kb(cat_key: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for name in BUILDS[cat_key]["items"]:
        kb.button(text=name, callback_data=f"item:{cat_key}:{name}")
    kb.button(text="⬅️ Назад", callback_data="back")
    kb.adjust(1)
    return kb.as_markup()


@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "Привет! Я бот для Chicken Gun 🐔\n"
        "Выбери категорию, и я дам подходящую постройку (билд):",
        reply_markup=main_menu_kb(),
    )


@dp.message(Command("builds"))
async def builds_handler(message: Message):
    await message.answer("Выбери категорию:", reply_markup=main_menu_kb())


@dp.callback_query(F.data.startswith("cat:"))
async def category_handler(call: CallbackQuery):
    cat_key = call.data.split(":", 1)[1]
    cat = BUILDS.get(cat_key)
    if not cat:
        await call.answer("Категория не найдена", show_alert=True)
        return
    await call.message.edit_text(
        f"{cat['title']} — выбери постройку:",
        reply_markup=items_kb(cat_key),
    )
    await call.answer()


@dp.callback_query(F.data.startswith("item:"))
async def item_handler(call: CallbackQuery):
    _, cat_key, name = call.data.split(":", 2)
    cat = BUILDS.get(cat_key)
    if not cat or name not in cat["items"]:
        await call.answer("Постройка не найдена", show_alert=True)
        return
    text = cat["items"][name]
    kb = InlineKeyboardBuilder()
    kb.button(text="⬅️ Назад к списку", callback_data=f"cat:{cat_key}")
    kb.button(text="🏠 В меню", callback_data="back")
    kb.adjust(1)
    await call.message.edit_text(f"<b>{name}</b>\n\n{text}", reply_markup=kb.as_markup(), parse_mode="HTML")
    await call.answer()


@dp.callback_query(F.data == "create_server")
async def create_server_handler(call: CallbackQuery):
    global server_counter
    server_counter += 1
    server_name = f"{SERVER_PREFIX} {server_counter}"

    kb = InlineKeyboardBuilder()
    kb.button(text="🖥 Создать ещё сервер", callback_data="create_server")
    kb.button(text="🏠 В меню", callback_data="back")
    kb.adjust(1)

    await call.message.edit_text(
        f"✅ Сервер создан!\nНазвание: <b>{server_name}</b>",
        reply_markup=kb.as_markup(),
        parse_mode="HTML",
    )
    await call.answer(f"Сервер {server_name} создан")


@dp.callback_query(F.data == "back")
async def back_handler(call: CallbackQuery):
    await call.message.edit_text("Выбери категорию:", reply_markup=main_menu_kb())
    await call.answer()


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
