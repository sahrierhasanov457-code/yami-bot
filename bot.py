import asyncio
import time
import json
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
)
from aiogram.enums import ChatMemberStatus
from aiogram.types import ChatMemberUpdated

# ================= НАСТРОЙКИ =================
BOT_TOKEN = "9133950532:AAEJhUsYSTJMHBNoQhgkftKc-fQNFodf3SI"
BOT_USERNAME = "YamiHelperRuBot"
MAIN_ADMIN = 6651162202  # твой ID (6 уровень)

CHANNEL = "https://t.me/pubgmobileapkobbofficial"
CHAT = "https://t.me/+tAXgewTlgRQ5MWQy"
TUTORIALS = "https://t.me/+Whd60yxMt2IwN2My"
PRIVATE_SOFT = "https://t.me/+ccZ9dbiyxl40NWFi"
OWNER = "https://t.me/yami_owner"
MANAGER = "https://t.me/TTBUBLIKI"

DATA_FILE = "data.json"

# ================= ФАЙЛЫ =================
FILES = {
    "GL": {
        "32 APK": "https://t.me/pubgmobileapkobbofficial/28",
        "64 APK": "https://t.me/pubgmobileapkobbofficial/29",
    },
    "VN": {
        "32 APK": "https://t.me/pubgmobileapkobbofficial/26",
        "64 APK": "https://t.me/pubgmobileapkobbofficial/27",
    },
    "KR": {
        "32 APK": "https://t.me/pubgmobileapkobbofficial/32",
        "64 APK": "https://t.me/pubgmobileapkobbofficial/30",
        "32 OBB": "https://t.me/pubgmobileapkobbofficial/33",
        "64 OBB": "https://t.me/pubgmobileapkobbofficial/31",
    },
    "LIGHT": {
        "32 APK": "https://t.me/pubgmobileapkobbofficial/34",
        "64 APK": "https://t.me/pubgmobileapkobbofficial/35",
    },
    "TW": {
        "32 APK": "https://t.me/pubgmobileapkobbofficial/37",
        "64 APK": "https://t.me/pubgmobileapkobbofficial/36",
    },
}

VIDEOS = {
    "установка": TUTORIALS,
    "туториал": TUTORIALS,
    "обзор": CHANNEL,
}

ALIASES = {
    "!гл": "GL", "!gl": "GL", "!глобал": "GL",
    "!вн": "VN", "!vn": "VN", "!вьетнам": "VN",
    "!кр": "KR", "!kr": "KR", "!корея": "KR",
    "!лайт": "LIGHT", "!light": "LIGHT",
    "!тв": "TW", "!tw": "TW", "!тайвань": "TW",
}

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

last_msg = {}
COOLDOWN = 2
pending_reply = {}
QUESTIONS = []

# ================= ДАННЫЕ =================
DEFAULT_DATA = {
    "mods": {},  # {"username": 3} — @username -> уровень (2-5)
    "rules": (
        "📜 <b>Правила чата:</b>\n"
        "1. Без спама и рекламы\n"
        "2. Без оскорблений\n"
        "3. Вопросы — по теме\n"
        "4. Ссылки только по делу"
    ),
    "welcome": (
        "👋 Привет, <b>{name}</b>!\n\n"
        "Добро пожаловать в <b>Chatik YAMI</b> 🎮\n\n"
        "📌 Навигация — в закреплённом сообщении.\n"
        "❓ Вопросы — в личке боту @YamiHelperRuBot."
    ),
}

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "mods" not in data:
                    data["mods"] = {}
                return data
        except Exception:
            return DEFAULT_DATA.copy()
    return DEFAULT_DATA.copy()

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

DATA = load_data()

# ================= УРОВНИ ДОСТУПА =================
def get_level(user) -> int:
    """Возвращает уровень пользователя: 1-6."""
    if user.id == MAIN_ADMIN:
        return 6
    username = (user.username or "").lower()
    mods = {k.lower(): v for k, v in DATA["mods"].items()}
    return mods.get(username, 1)

def is_admin(user) -> bool:
    return get_level(user) >= 3

def is_deputy(user) -> bool:
    return get_level(user) >= 5

def is_main(user) -> bool:
    return get_level(user) == 6

# ================= КЛАВИАТУРЫ =================
def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📦 APK OBB", url=CHANNEL),
         InlineKeyboardButton(text="💬 Чатик", url=CHAT)],
        [InlineKeyboardButton(text="📚 Туториалы", url=TUTORIALS),
         InlineKeyboardButton(text="🎮 Приватный софт", url=PRIVATE_SOFT)],
        [InlineKeyboardButton(text="👑 Владелец", url=OWNER),
         InlineKeyboardButton(text="🛡️ Менеджер", url=MANAGER)],
    ])

def region_menu(region: str):
    files = FILES[region]
    buttons = []
    row = []
    for name, url in files.items():
        row.append(InlineKeyboardButton(text=f"{region} {name}", url=url))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def versions_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇻🇳 VN 32", url=FILES["VN"]["32 APK"]),
         InlineKeyboardButton(text="🇻🇳 VN 64", url=FILES["VN"]["64 APK"])],
        [InlineKeyboardButton(text="🌎 GL 32", url=FILES["GL"]["32 APK"]),
         InlineKeyboardButton(text="🌎 GL 64", url=FILES["GL"]["64 APK"])],
        [InlineKeyboardButton(text="🇰🇷 KR 32", url=FILES["KR"]["32 APK"]),
         InlineKeyboardButton(text="🇰🇷 KR 64", url=FILES["KR"]["64 APK"])],
        [InlineKeyboardButton(text="🌍 LIGHT 32", url=FILES["LIGHT"]["32 APK"]),
         InlineKeyboardButton(text="🌍 LIGHT 64", url=FILES["LIGHT"]["64 APK"])],
        [InlineKeyboardButton(text="🌏 TW 32", url=FILES["TW"]["32 APK"]),
         InlineKeyboardButton(text="🌏 TW 64", url=FILES["TW"]["64 APK"])],
    ])

def video_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📹 Установка APK+OBB", url=VIDEOS["установка"]),
         InlineKeyboardButton(text="🎮 Обзор", url=VIDEOS["обзор"])],
        [InlineKeyboardButton(text="📚 Туториал", url=VIDEOS["туториал"])],
    ])

def reply_kb(user_id: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✉️ Ответить", callback_data=f"reply_{user_id}")]
    ])

# ================= FAQ =================
FAQ = {
    "как установить": (
        "📦 <b>Как установить APK + OBB:</b>\n\n"
        "1. Скачай APK и OBB\n"
        "2. Установи APK\n"
        "3. Распакуй OBB в <code>Android/obb/</code>\n"
        "4. Запусти игру\n\n"
        "Видео: " + TUTORIALS
    ),
    "как скачать": "📥 Все версии в закрепе канала:\n" + CHANNEL,
    "где скачать": "📥 Все версии в закрепе канала:\n" + CHANNEL,
    "не работает": (
        "⚠️ Проверь:\n"
        "• OBB в <code>Android/obb/</code>\n"
        "• Версия APK = версии OBB\n"
        "• Достаточно места\n\n"
        "Не помогло? " + CHAT
    ),
    "вылетает": "⚠️ Попробуй переустановить APK и заново распаковать OBB. Если не помогло — напиши в чат: " + CHAT,
    "лагает": "📱 Попробуй снизить настройки графики, закрыть фоновые приложения
