import asyncio
import html
import logging
import os
import sqlite3
from pathlib import Path
from typing import Optional

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

# =========================================================
# YAMI BOT — aiogram 3
# =========================================================
BOT_TOKEN = os.getenv("BOT_TOKEN", "ВСТАВЬ_ТОКЕН_СЮДА")
ADMIN_IDS = {
    int(value.strip())
    for value in os.getenv("ADMIN_IDS", "").split(",")
    if value.strip().isdigit()
}

DB_PATH = Path("yami_bot.sqlite3")
MAX_LEVEL = 100
XP_PER_MESSAGE = 5
ANIMATION_STEPS = 5
ANIMATION_DELAY = 0.3

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("YAMI BOT")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# ------------------------- DATABASE -------------------------

def db_connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with db_connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT NOT NULL DEFAULT '',
                xp INTEGER NOT NULL DEFAULT 0
            )
        """)
        db.commit()


def register_user(user_id: int, username: Optional[str], first_name: str) -> None:
    with db_connect() as db:
        db.execute(
            """
            INSERT INTO users (user_id, username, first_name, xp)
            VALUES (?, ?, ?, 0)
            ON CONFLICT(user_id) DO UPDATE SET
                username = excluded.username,
                first_name = excluded.first_name
            """,
            (user_id, username, first_name),
        )
        db.commit()


def add_xp(user_id: int, username: Optional[str], first_name: str, amount: int) -> int:
    register_user(user_id, username, first_name)
    with db_connect() as db:
        db.execute(
            "UPDATE users SET xp = xp + ? WHERE user_id = ?",
            (amount, user_id),
        )
        row = db.execute(
            "SELECT xp FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
        db.commit()
        return int(row["xp"]) if row else 0


def get_xp(user_id: int) -> int:
    with db_connect() as db:
        row = db.execute(
            "SELECT xp FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
    return int(row["xp"]) if row else 0


def get_user_count() -> int:
    with db_connect() as db:
        row = db.execute("SELECT COUNT(*) AS count FROM users").fetchone()
    return int(row["count"]) if row else 0


# ---------------------- LEVEL SYSTEM -----------------------

def xp_needed_for_level(level: int) -> int:
    """XP needed to move from this level to the next."""
    return 100 * level


def get_level_progress(user_id: int) -> tuple[int, int, int, int]:
    total_xp = get_xp(user_id)
    remaining = total_xp
    level = 1

    while level < MAX_LEVEL:
        needed = xp_needed_for_level(level)
        if remaining < needed:
            percent = int((remaining / needed) * 100) if needed else 0
            return level, remaining, needed, max(0, min(100, percent))
        remaining -= needed
        level += 1

    # At maximum level, the progress bar is full.
    needed = xp_needed_for_level(MAX_LEVEL)
    return MAX_LEVEL, min(remaining, needed), needed, 100


def format_xp_bar(percent: int, length: int = 10) -> str:
    percent = max(0, min(100, percent))
    filled = round(length * percent / 100)
    return "█" * filled + "░" * (length - filled)


# ------------------------- KEYBOARDS -----------------------

def main_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📦 APK / OBB", callback_data="section:apk"),
        InlineKeyboardButton(text="🔒 Приватный софт", callback_data="section:software"),
    )
    builder.row(
        InlineKeyboardButton(text="👑 Владелец", callback_data="section:owner"),
        InlineKeyboardButton(text="💼 Менеджер", callback_data="section:manager"),
    )
    builder.row(
        InlineKeyboardButton(text="📚 Туториалы", callback_data="section:tutorials"),
        InlineKeyboardButton(text="💬 Чатик", callback_data="section:chat"),
    )
    builder.row(InlineKeyboardButton(text="⭐ Мой XP и уровень", callback_data="my_xp"))
    return builder.as_markup()


def back_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="⬅️ Главное меню", callback_data="home"))
    return builder.as_markup()


SECTIONS = {
    "apk": (
        "📦 APK / OBB",
        "Здесь будут APK и OBB-файлы YAMI KFG.",
        "https://t.me/your_channel",
    ),
    "software": (
        "🔒 Приватный софт",
        "Раздел приватного софта. Добавь сюда описание и ссылку.",
        "https://t.me/your_channel",
    ),
    "owner": (
        "👑 Владелец",
        "Добавь сюда имя и Telegram-контакт владельца.",
        "https://t.me/your_username",
    ),
    "manager": (
        "💼 Менеджер",
        "Добавь сюда имя и Telegram-контакт менеджера.",
        "https://t.me/your_username",
    ),
    "tutorials": (
        "📚 Туториалы",
        "Инструкции и обучающие материалы YAMI KFG.",
        "https://t.me/your_channel",
    ),
    "chat": (
        "💬 Чатик",
        "Присоединяйся к общению YAMI KFG!",
        "https://t.me/your_chat",
    ),
}


# -------------------------- COMMANDS -----------------------

@dp.message(Command("start"))
async def cmd_start(message: Message):
    if message.from_user:
        register_user(
            message.from_user.id,
            message.from_user.username,
            message.from_user.first_name,
        )
    await message.answer(
        "✨ <b>Добро пожаловать в YAMI BOT!</b>\n\n"
        "Твой помощник проекта <b>YAMI KFG</b>.\n"
        "Выбирай нужный раздел 👇",
        reply_markup=main_keyboard(),
        parse_mode="HTML",
    )


@dp.message(Command("xp", "уровень", "lvl"))
async def cmd_xp(message: Message):
    if message.chat.type == "channel" or not message.from_user:
        return

    target = (
        message.reply_to_message.from_user
        if message.reply_to_message and message.reply_to_message.from_user
        else message.from_user
    )

    register_user(target.id, target.username, target.first_name)
    lvl, cur, need, pct = get_level_progress(target.id)
    xp = get_xp(target.id)

    # Первый кадр — пустая шкала.
    msg = await message.answer(
        f"📊 <b>XP и уровень</b>\n\n"
        f"👤 <b>{html.escape(target.first_name)}</b>\n\n"
        f"🎯 <b>Уровень:</b> {lvl}/{MAX_LEVEL}\n"
        f"📈 <b>XP:</b> {xp}\n"
        f"📊 <b>Прогресс:</b> {cur}/{need} (0%)\n"
        f"<code>{format_xp_bar(0)}</code>\n\n"
        f"💬 <b>За сообщение:</b> +{XP_PER_MESSAGE} XP",
        parse_mode="HTML",
    )

    # Плавная анимация прогресса.
    for i in range(1, ANIMATION_STEPS + 1):
        await asyncio.sleep(ANIMATION_DELAY)
        cur_pct = int(pct * i / ANIMATION_STEPS)
        bar = format_xp_bar(cur_pct)

        try:
            await msg.edit_text(
                f"📊 <b>XP и уровень</b>\n\n"
                f"👤 <b>{html.escape(target.first_name)}</b>\n\n"
                f"🎯 <b>Уровень:</b> {lvl}/{MAX_LEVEL}\n"
                f"📈 <b>XP:</b> {xp}\n"
                f"📊 <b>Прогресс:</b> {cur}/{need} ({cur_pct}%)\n"
                f"<code>{bar}</code>\n\n"
                f"💬 <b>За сообщение:</b> +{XP_PER_MESSAGE} XP",
                parse_mode="HTML",
            )
        except Exception as error:
            logger.debug("Не удалось обновить XP-анимацию: %s", error)
            break


@dp.message(Command("admin"))
async def cmd_admin(message: Message):
    if not message.from_user or message.from_user.id not in ADMIN_IDS:
        await message.answer("⛔ У тебя нет доступа к админ-панели.")
        return

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📊 Статистика", callback_data="admin:stats"))
    builder.row(InlineKeyboardButton(text="⬅️ Главное меню", callback_data="home"))
    await message.answer(
        "🛠 <b>Админ-панель YAMI BOT</b>",
        reply_markup=builder.as_markup(),
        parse_mode="HTML",
    )


# ---------------------- CALLBACK BUTTONS -------------------

@dp.callback_query(F.data == "home")
async def callback_home(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "✨ <b>YAMI BOT</b>\n\nВыбери нужный раздел:",
        reply_markup=main_keyboard(),
        parse_mode="HTML",
    )


@dp.callback_query(F.data == "my_xp")
async def callback_my_xp(callback: CallbackQuery):
    await callback.answer()
    user = callback.from_user
    register_user(user.id, user.username, user.first_name)
    lvl, cur, need, pct = get_level_progress(user.id)
    xp = get_xp(user.id)

    await callback.message.edit_text(
        f"⭐ <b>ТВОЙ XP И УРОВЕНЬ</b>\n\n"
        f"👤 {html.escape(user.first_name)}\n"
        f"🎯 Уровень: <b>{lvl}/{MAX_LEVEL}</b>\n"
        f"📈 Всего XP: <b>{xp}</b>\n"
        f"📊 Прогресс: <b>{cur}/{need} ({pct}%)</b>\n"
        f"<code>{format_xp_bar(pct)}</code>\n\n"
        f"💬 За сообщение: +{XP_PER_MESSAGE} XP",
        reply_markup=back_keyboard(),
        parse_mode="HTML",
    )


@dp.callback_query(F.data.startswith("section:"))
async def callback_section(callback: CallbackQuery):
    await callback.answer()
    key = callback.data.split(":", 1)[1]
    section = SECTIONS.get(key)

    if not section:
        await callback.message.edit_text(
            "Этот раздел пока не настроен.",
            reply_markup=back_keyboard(),
        )
        return

    title, description, url = section
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔗 Открыть раздел", url=url))
    builder.row(InlineKeyboardButton(text="⬅️ Назад", callback_data="home"))

    await callback.message.edit_text(
        f"<b>{html.escape(title)}</b>\n\n{html.escape(description)}",
        reply_markup=builder.as_markup(),
        parse_mode="HTML",
    )


@dp.callback_query(F.data == "admin:stats")
async def callback_admin_stats(callback: CallbackQuery):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return

    await callback.answer()
    await callback.message.edit_text(
        f"📊 <b>Статистика YAMI BOT</b>\n\n"
        f"👥 Пользователей: <b>{get_user_count()}</b>",
        reply_markup=back_keyboard(),
        parse_mode="HTML",
    )


# --------------------- XP FOR MESSAGES ---------------------

@dp.message(F.text)
async def award_xp_for_message(message: Message):
    # XP начисляется за обычные текстовые сообщения, не за команды.
    if message.chat.type == "channel":
        return
    if not message.from_user or message.from_user.is_bot:
        return
    if message.text.startswith("/"):
        return

    user = message.from_user
    total_xp = add_xp(
        user.id,
        user.username,
        user.first_name,
        XP_PER_MESSAGE,
    )
    logger.debug("User %s earned XP; total=%s", user.id, total_xp)


# --------------------------- RUN ---------------------------

async def main():
    if not BOT_TOKEN or BOT_TOKEN == "ВСТАВЬ_ТОКЕН_СЮДА":
        raise RuntimeError(
            "Укажи токен бота в BOT_TOKEN или переменной окружения BOT_TOKEN."
        )

    init_db()
    logger.info("YAMI BOT запускается...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("YAMI BOT остановлен.")
