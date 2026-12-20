# bot.py — Yami Support Bot (monolith, SQLite, aiogram 3.x)
import asyncio
import io
import json
import logging
import os
import random
import re
import time
from datetime import datetime

import aiosqlite
from aiogram import Bot, Dispatcher, F, html
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ChatMemberStatus, ParseMode
from aiogram.filters import Command
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    ChatMemberUpdated,
    ChatPermissions,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from dotenv import load_dotenv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ================= ЛОГИ =================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("yami")

# ================= НАСТРОЙКИ =================
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
MAIN_ADMIN = int(os.getenv("MAIN_ADMIN", "0"))
if not BOT_TOKEN:
    raise SystemExit("❌ BOT_TOKEN не задан в .env")

BOT_USERNAME = "YamiSupportBot"

CHANNEL = "https://t.me/pubgmobileapkobbofficial"
CHAT = "https://t.me/+tAXgewTlgRQ5MWQy"
TUTORIALS = "https://t.me/+Whd60yxMt2IwN2My"
PRIVATE_SOFT = "https://t.me/+ccZ9dbiyxl40NWFi"
OWNER = "https://t.me/yami_owner"
MANAGER = "https://t.me/TTBUBLIKI"

FORCE_CHANNELS = [
    (-1005609495041, "https://t.me/+tAXgewTlgRQ5MWQy"),
    (-1002302737947, "https://t.me/+xsi1XVDuzFk5NmI6"),
    (-1005981948562, "https://t.me/+4rrCTX72i-RhZTVi"),
]
PRIVATE_CHANNEL_LINK = "https://t.me/+tAXgewTlgRQ5MWQy"

RANKS = {
    6: "👑 Владыка YAMI",
    5: "💎 Заместитель",
    4: "🔥 Старший модератор",
    3: "⚡ Модератор",
    2: "🌟 Помощник",
    1: "🍀 Наблюдатель",
}

VIP_LEVELS = {
    "bronze":  {"name": "🥉 Бронза",  "emoji": "🥉"},
    "silver":  {"name": "🥈 Серебро", "emoji": "🥈"},
    "gold":    {"name": "🥇 Золото",  "emoji": "🥇"},
    "diamond": {"name": "💎 Алмаз",   "emoji": "💎"},
    "legend":  {"name": "👑 Легенда", "emoji": "👑"},
}
DEFAULT_VIP = "gold"

AUTO_VIP_ENABLED = True
AUTO_VIP_MESSAGES = 5000
AUTO_VIP_DAYS = 14
AUTO_VIP_LEVEL = "gold"

AUTO_MUTE_18 = True
MUTE_SECONDS = 86400
BAD_WORDS = ["18+", "порно", "секс", "xxx", "nude", "эротика", "интим", "прон"]

WARN_AUTO_REMOVE_DAYS = 7
LINK_MUTE_SECONDS = 86400
LINK_FILTER_ENABLED = True

LINK_REGEX = re.compile(
    r"(https?://\S+|www\.\S+|t\.me/\S+|telegram\.me/\S+|"
    r"\b\w+\.(com|ru|net|org|io|me|gg|xyz|tk|info|site|online|club|app|dev)\b)",
    re.IGNORECASE,
)

ANTISPAM_ENABLED = True
SPAM_LIMIT = 3
SPAM_WINDOW = 3
SPAM_WARNS_TO_MUTE = 3
SPAM_MUTE_SECONDS = 3600

XP_PER_MESSAGE = 5
XP_LEVEL_BASE = 100
XP_LEVEL_MULTIPLIER = 1.5
MAX_LEVEL = 100

FILES = {
    "GL": {"32 APK": "https://t.me/pubgmobileapkobbofficial/28", "64 APK": "https://t.me/pubgmobileapkobbofficial/29"},
    "VN": {"32 APK": "https://t.me/pubgmobileapkobbofficial/26", "64 APK": "https://t.me/pubgmobileapkobbofficial/27"},
    "KR": {"32 APK": "https://t.me/pubgmobileapkobbofficial/32", "64 APK": "https://t.me/pubgmobileapkobbofficial/30",
           "32 OBB": "https://t.me/pubgmobileapkobbofficial/33", "64 OBB": "https://t.me/pubgmobileapkobbofficial/31"},
    "LIGHT": {"32 APK": "https://t.me/pubgmobileapkobbofficial/34", "64 APK": "https://t.me/pubgmobileapkobbofficial/35"},
    "TW": {"32 APK": "https://t.me/pubgmobileapkobbofficial/37", "64 APK": "https://t.me/pubgmobileapkobbofficial/36"},
}

VIDEOS = {"установка": TUTORIALS, "туториал": TUTORIALS, "обзор": CHANNEL}

ALIASES = {
    "!гл": "GL", "!gl": "GL", "!глобал": "GL",
    "!вн": "VN", "!vn": "VN", "!вьетнам": "VN",
    "!кр": "KR", "!kr": "KR", "!корея": "KR",
    "!лайт": "LIGHT", "!light": "LIGHT",
    "!тв": "TW", "!tw": "TW", "!тайвань": "TW",
}

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

DEFAULT_RULES = (
    "📜 <b>Правила чата:</b>\n\n1️⃣ Без спама и рекламы\n2️⃣ Без оскорблений\n"
    "3️⃣ Вопросы — по теме\n4️⃣ Ссылки запрещены (мут 24ч)"
)
DEFAULT_WELCOME = (
    "👋 <b>Привет, {name}!</b>\n\nДобро пожаловать в <b>Chatik YAMI</b> 🎮\n\n"
    "📌 Навигация — в закреплённом сообщении.\n❓ Вопросы — в личке боту @YamiSupportBot."
)

# ================= ПАМЯТЬ =================
last_msg: dict[int, float] = {}
COOLDOWN = 2
pending_reply: dict[int, tuple[int, float]] = {}
REPLY_TIMEOUT = 600
pending_suggestion: set[int] = set()
USER_CACHE: dict[str, int] = {}
SPAM_TRACK: dict[int, list[float]] = {}

# ================= SQLITE =================
DB_PATH = "yami.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS stats (
    user_id INTEGER PRIMARY KEY, name TEXT DEFAULT '', username TEXT DEFAULT '',
    messages TEXT DEFAULT '[]');
CREATE TABLE IF NOT EXISTS warns (
    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
    reason TEXT, time REAL, mod_id INTEGER, mod_name TEXT);
CREATE TABLE IF NOT EXISTS vip (
    user_id INTEGER PRIMARY KEY, level TEXT, name TEXT, since REAL, expires REAL,
    mod_id INTEGER, mod_name TEXT);
CREATE TABLE IF NOT EXISTS xp (user_id INTEGER PRIMARY KEY, xp INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS achievements (
    user_id INTEGER, code TEXT, PRIMARY KEY (user_id, code));
CREATE TABLE IF NOT EXISTS badges (
    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, badge TEXT,
    time REAL, mod_id INTEGER, mod_name TEXT, UNIQUE(user_id, badge));
CREATE TABLE IF NOT EXISTS mods (
    username TEXT PRIMARY KEY, level INTEGER, name TEXT);
CREATE TABLE IF NOT EXISTS kv (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS auto_vip_given (user_id INTEGER PRIMARY KEY);
"""


class DB:
    def __init__(self, path=DB_PATH):
        self.path = path
        self._conn = None

    async def connect(self):
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.executescript(SCHEMA)
        await self._conn.commit()

    async def close(self):
        if self._conn:
            await self._conn.close()

    async def record_message(self, user_id, name, username):
        now = time.time()
        async with self._conn.execute(
            "SELECT messages FROM stats WHERE user_id=?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
        msgs = json.loads(row["messages"]) if row else []
        msgs.append(now)
        if len(msgs) > 5000:
            msgs = msgs[-5000:]
        await self._conn.execute(
            """INSERT INTO stats(user_id, name, username, messages) VALUES(?,?,?,?)
               ON CONFLICT(user_id) DO UPDATE SET
                 name=excluded.name, username=excluded.username, messages=excluded.messages""",
            (user_id, name, username, json.dumps(msgs)),
        )
        await self._conn.commit()

    async def get_messages(self, user_id):
        async with self._conn.execute(
            "SELECT messages FROM stats WHERE user_id=?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
        return json.loads(row["messages"]) if row else []

    async def all_stats(self):
        async with self._conn.execute("SELECT * FROM stats") as cur:
            return [dict(r) for r in await cur.fetchall()]

    async def add_warn(self, user_id, reason, mod_id, mod_name):
        await self._conn.execute(
            "INSERT INTO warns(user_id, reason, time, mod_id, mod_name) VALUES(?,?,?,?,?)",
            (user_id, reason, time.time(), mod_id, mod_name),
        )
        await self._conn.commit()
        return await self.count_warns(user_id)

    async def count_warns(self, user_id):
        async with self._conn.execute(
            "SELECT COUNT(*) c FROM warns WHERE user_id=?", (user_id,)
        ) as cur:
            return (await cur.fetchone())["c"]

    async def get_warns(self, user_id):
        async with self._conn.execute(
            "SELECT * FROM warns WHERE user_id=? ORDER BY time", (user_id,)
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]

    async def remove_last_warn(self, user_id):
        async with self._conn.execute(
            "SELECT id FROM warns WHERE user_id=? ORDER BY time DESC LIMIT 1", (user_id,)
        ) as cur:
            row = await cur.fetchone()
        if not row:
            return False
        await self._conn.execute("DELETE FROM warns WHERE id=?", (row["id"],))
        await self._conn.commit()
        return True

    async def clear_warns(self, user_id):
        await self._conn.execute("DELETE FROM warns WHERE user_id=?", (user_id,))
        await self._conn.commit()

    async def auto_remove_old_warns(self, days):
        cutoff = time.time() - days * 86400
        await self._conn.execute("DELETE FROM warns WHERE time < ?", (cutoff,))
        await self._conn.commit()

    async def add_vip(self, user_id, level, name, days, mod_id, mod_name):
        now = time.time()
        await self._conn.execute(
            """INSERT INTO vip(user_id, level, name, since, expires, mod_id, mod_name)
               VALUES(?,?,?,?,?,?,?)
               ON CONFLICT(user_id) DO UPDATE SET
                 level=excluded.level, name=excluded.name, since=excluded.since,
                 expires=excluded.expires, mod_id=excluded.mod_id, mod_name=excluded.mod_name""",
            (user_id, level, name, now, now + days * 86400, mod_id, mod_name),
        )
        await self._conn.commit()

    async def get_vip(self, user_id):
        async with self._conn.execute(
            "SELECT * FROM vip WHERE user_id=?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
        if not row:
            return None
        vip = dict(row)
        if vip["expires"] and time.time() > vip["expires"]:
            await self.remove_vip(user_id)
            return None
        return vip

    async def remove_vip(self, user_id):
        await self._conn.execute("DELETE FROM vip WHERE user_id=?", (user_id,))
        await self._conn.commit()

    async def all_vip(self):
        async with self._conn.execute("SELECT * FROM vip") as cur:
            return [dict(r) for r in await cur.fetchall()]

    async def auto_remove_expired_vip(self):
        await self._conn.execute(
            "DELETE FROM vip WHERE expires > 0 AND expires < ?", (time.time(),)
        )
        await self._conn.commit()

    async def get_xp(self, user_id):
        async with self._conn.execute(
            "SELECT xp FROM xp WHERE user_id=?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
        return row["xp"] if row else 0

    async def add_xp(self, user_id, amount):
        await self._conn.execute(
            """INSERT INTO xp(user_id, xp) VALUES(?,?)
               ON CONFLICT(user_id) DO UPDATE SET xp = xp + ?""",
            (user_id, amount, amount),
        )
        await self._conn.commit()
        return await self.get_xp(user_id)

    async def get_achievements(self, user_id):
        async with self._conn.execute(
            "SELECT code FROM achievements WHERE user_id=?", (user_id,)
        ) as cur:
            return [r["code"] for r in await cur.fetchall()]

    async def add_achievement(self, user_id, code):
        await self._conn.execute(
            "INSERT OR IGNORE INTO achievements(user_id, code) VALUES(?,?)", (user_id, code)
        )
        await self._conn.commit()

    async def add_badge(self, user_id, badge, mod_id, mod_name):
        try:
            await self._conn.execute(
                "INSERT INTO badges(user_id, badge, time, mod_id, mod_name) VALUES(?,?,?,?,?)",
                (user_id, badge, time.time(), mod_id, mod_name),
            )
            await self._conn.commit()
            return True
        except aiosqlite.IntegrityError:
            return False

    async def remove_badge(self, user_id, badge):
        cur = await self._conn.execute(
            "DELETE FROM badges WHERE user_id=? AND badge=?", (user_id, badge)
        )
        await self._conn.commit()
        return cur.rowcount > 0

    async def get_badges(self, user_id):
        async with self._conn.execute(
            "SELECT * FROM badges WHERE user_id=? ORDER BY time", (user_id,)
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]

    async def get_mod(self, username):
        async with self._conn.execute(
            "SELECT * FROM mods WHERE username=?", (username.lower(),)
        ) as cur:
            row = await cur.fetchone()
        return dict(row) if row else None

    async def set_mod(self, username, level, name):
        await self._conn.execute(
            """INSERT INTO mods(username, level, name) VALUES(?,?,?)
               ON CONFLICT(username) DO UPDATE SET level=excluded.level, name=excluded.name""",
            (username.lower(), level, name),
        )
        await self._conn.commit()

    async def del_mod(self, username):
        await self._conn.execute("DELETE FROM mods WHERE username=?", (username.lower(),))
        await self._conn.commit()

    async def all_mods(self):
        async with self._conn.execute("SELECT * FROM mods ORDER BY level DESC") as cur:
            return [dict(r) for r in await cur.fetchall()]

    async def kv_get(self, key, default=None):
        async with self._conn.execute(
            "SELECT value FROM kv WHERE key=?", (key,)
        ) as cur:
            row = await cur.fetchone()
        return json.loads(row["value"]) if row else default

    async def kv_set(self, key, value):
        await self._conn.execute(
            """INSERT INTO kv(key, value) VALUES(?,?)
               ON CONFLICT(key) DO UPDATE SET value=excluded.value""",
            (key, json.dumps(value, ensure_ascii=False)),
        )
        await self._conn.commit()

    async def auto_vip_given(self, user_id):
        async with self._conn.execute(
            "SELECT 1 FROM auto_vip_given WHERE user_id=?", (user_id,)
        ) as cur:
            return (await cur.fetchone()) is not None

    async def mark_auto_vip(self, user_id):
        await self._conn.execute(
            "INSERT OR IGNORE INTO auto_vip_given(user_id) VALUES(?)", (user_id,)
        )
        await self._conn.commit()


db = DB()

# ================= ХЕЛПЕРЫ ПРАВ =================
async def get_mod_info(username: str):
    if not username:
        return None
    return await db.get_mod(username.lower())


async def get_level(user) -> int:
    if user.id == MAIN_ADMIN:
        return 6
    if getattr(user, "username", None):
        info = await get_mod_info(user.username)
        if info:
            return int(info.get("level", 0))
    return 0


async def is_mod(user) -> bool: return await get_level(user) >= 1
async def can_add_mods(user) -> bool: return await get_level(user) >= 4
async def can_edit_content(user) -> bool: return await get_level(user) >= 5
async def can_mute(user) -> bool: return await get_level(user) >= 2
async def can_ban(user) -> bool: return await get_level(user) >= 3
async def can_vip(user) -> bool: return await get_level(user) >= 4


def is_bad_content(text: str) -> bool:
    if not text:
        return False
    low = text.lower()
    return any(w in low for w in BAD_WORDS)


def has_link(text: str) -> bool:
    if not text:
        return False
    return bool(LINK_REGEX.search(text))


def is_caps(text: str) -> bool:
    if not text or len(text) < 12:
        return False
    words = text.split()
    letters = [c for c in text if c.isalpha()]
    if len(letters) < 8:
        return False
    long_letters = [c for w in words if len([x for x in w if x.isalpha()]) >= 5
                    for c in w if c.isalpha()]
    if len(long_letters) < 6:
        return False
    caps = sum(1 for c in long_letters if c.isupper())
    return caps / len(long_letters) > 0.7


async def find_id_by_username(username: str):
    uname = username.lower().lstrip("@")
    if uname in USER_CACHE:
        return USER_CACHE[uname]
    for row in await db.all_stats():
        if (row.get("username") or "").lower() == uname:
            USER_CACHE[uname] = row["user_id"]
            return row["user_id"]
    return None


# ================= FORCE SUB =================
async def check_subscriptions(user_id: int) -> list:
    if user_id == MAIN_ADMIN:
        return []
    for row in await db.all_stats():
        if row["user_id"] == user_id:
            uname = (row.get("username") or "").lower()
            if uname and await db.get_mod(uname):
                return []
            break
    not_subbed = []
    for chat_id, url in FORCE_CHANNELS:
        try:
            member = await bot.get_chat_member(chat_id, user_id)
            if member.status not in ("member", "administrator", "creator"):
                not_subbed.append((chat_id, url))
        except Exception as e:
            logger.warning("check_subscriptions error %s: %s", chat_id, e)
    return not_subbed


def sub_keyboard(not_subbed):
    kb = [[InlineKeyboardButton(text=f"📢 Подписаться на канал #{i}", url=url)]
          for i, (_, url) in enumerate(not_subbed, 1)]
    kb.append([InlineKeyboardButton(text="✅ Проверить", callback_data="check_sub")])
    return InlineKeyboardMarkup(inline_keyboard=kb)


@dp.callback_query(F.data == "check_sub")
async def cb_check_sub(callback: CallbackQuery):
    not_subbed = await check_subscriptions(callback.from_user.id)
    if not_subbed:
        await callback.answer("❌ Ты ещё не подписан на все каналы", show_alert=True)
        await callback.message.edit_reply_markup(reply_markup=sub_keyboard(not_subbed))
        return
    await callback.answer("✅ Подписка подтверждена!")
    text = "🎉 <b>Добро пожаловать!</b>"
    if PRIVATE_CHANNEL_LINK:
        text += f"\n\nСсылка на приватный канал:\n{PRIVATE_CHANNEL_LINK}"
    await callback.message.answer(text)


@dp.chat_join_request()
async def on_join_request(event):
    user_id = event.from_user.id
    not_subbed = await check_subscriptions(user_id)
    if not not_subbed:
        try:
            await bot.approve_chat_join_request(event.chat.id, user_id)
            try:
                await bot.send_message(user_id, "✅ Заявка одобрена! Добро пожаловать в канал.")
            except Exception:
                pass
        except Exception as e:
            logger.warning("approve error: %s", e)
    else:
        try:
            await bot.send_message(
                user_id, "🔒 <b>Для одобрения заявки подпишись на каналы:</b>",
                reply_markup=sub_keyboard(not_subbed),
            )
        except Exception as e:
            logger.warning("join_request notify error: %s", e)


# ================= XP =================
async def get_xp(user_id: int) -> int: return await db.get_xp(user_id)
async def add_xp(user_id: int, amount: int) -> int: return await db.add_xp(user_id, amount)


async def get_level_progress(user_id: int):
    xp = await db.get_xp(user_id)
    lvl, need, total_need = 1, XP_LEVEL_BASE, 0
    while lvl < MAX_LEVEL and xp >= total_need + need:
        total_need += need
        lvl += 1
        need = int(need * XP_LEVEL_MULTIPLIER)
    current = xp - total_need
    pct = min(100, int(current / need * 100)) if need > 0 else 100
    return lvl, current, need, pct


async def get_level_xp(user_id: int) -> int:
    return (await get_level_progress(user_id))[0]


def format_xp_bar(pct: int) -> str:
    filled = pct // 10
    return "█" * filled + "░" * (10 - filled)


# ================= ДОСТИЖЕНИЯ =================
ACHIEVEMENT_LIST = {
    "first_msg": {"name": "Первый шаг", "desc": "Первое сообщение", "emoji": "🟢"},
    "100_msg": {"name": "Болтун", "desc": "100 сообщений", "emoji": "🥇"},
    "500_msg": {"name": "Активный", "desc": "500 сообщений", "emoji": "🏅"},
    "1000_msg": {"name": "Ветеран", "desc": "1000 сообщений", "emoji": "🏆"},
    "5000_msg": {"name": "Легенда", "desc": "5000 сообщений", "emoji": "👑"},
    "lvl_10": {"name": "Десятка", "desc": "Уровень 10", "emoji": "🔟"},
    "lvl_25": {"name": "Опытный", "desc": "Уровень 25", "emoji": "⭐"},
    "lvl_50": {"name": "Мастер", "desc": "Уровень 50", "emoji": "🌟"},
    "vip": {"name": "VIP", "desc": "VIP-статус", "emoji": "💎"},
    "clean_rep": {"name": "Чистая репутация", "desc": "50+ сообщений и 0 варнов", "emoji": "🛡️"},
    "rep_10": {"name": "Уважаемый", "desc": "Репутация 10+", "emoji": "✨"},
}


async def check_achievements(user_id: int) -> list:
    earned = await db.get_achievements(user_id)
    new_ones = []
    msgs = await db.get_messages(user_id)
    total = len(msgs)
    lvl = await get_level_xp(user_id)
    vip = await is_vip(user_id)
    warns = await db.count_warns(user_id)
    prof = await db.kv_get(f"profile:{user_id}", {})
    rep = prof.get("reputation", 0)

    async def add(code):
        if code not in earned:
            await db.add_achievement(user_id, code)
            new_ones.append(code)

    if total >= 1: await add("first_msg")
    if total >= 100: await add("100_msg")
    if total >= 500: await add("500_msg")
    if total >= 1000: await add("1000_msg")
    if total >= 5000: await add("5000_msg")
    if lvl >= 10: await add("lvl_10")
    if lvl >= 25: await add("lvl_25")
    if lvl >= 50: await add("lvl_50")
    if vip: await add("vip")
    if warns == 0 and total >= 50: await add("clean_rep")
    if rep >= 10: await add("rep_10")
    return new_ones


async def format_achievements(user_id: int) -> str:
    earned = await db.get_achievements(user_id)
    text = "🏆 <b>Достижения</b>\n\n"
    for code, info in ACHIEVEMENT_LIST.items():
        if code in earned:
            text += f"{info['emoji']} <b>{info['name']}</b> — {info['desc']}\n"
        else:
            text += f"🔒 <s>{info['name']}</s> — {info['desc']}\n"
    text += f"\n📊 Получено: <b>{len(earned)}/{len(ACHIEVEMENT_LIST)}</b>"
    return text


# ================= БЕЙДЖИ =================
async def add_badge(user_id: int, badge: str, mod_id: int, mod_name: str) -> bool:
    return await db.add_badge(user_id, badge, mod_id, mod_name)


async def remove_badge(user_id: int, badge: str) -> bool:
    return await db.remove_badge(user_id, badge)


async def get_badges(user_id: int) -> list:
    return await db.get_badges(user_id)


async def format_badges(user_id: int) -> str:
    badges = await db.get_badges(user_id)
    if not badges:
        return "🏅 <b>Бейджи</b>\n\n📭 Пока нет бейджей."
    text = "🏅 <b>Бейджи</b>\n\n"
    for b in badges:
        t = time.strftime("%d.%m.%Y", time.localtime(b["time"]))
        text += f"🏅 <b>{html.quote(b['badge'])}</b>\n   📅 {t} • 👮 {html.quote(b['mod_name'])}\n"
    return text


# ================= ПРОФИЛЬ =================
async def get_profile(user_id: int) -> dict:
    key = f"profile:{user_id}"
    prof = await db.kv_get(key)
    if not prof:
        now = time.time()
        prof = {"first_seen": now, "last_active": now, "reputation": 0, "desc": "", "username": "", "name": ""}
        await db.kv_set(key, prof)
    return prof


async def update_profile_activity(user_id: int, username: str = "", name: str = ""):
    prof = await get_profile(user_id)
    prof["last_active"] = time.time()
    if username: prof["username"] = username
    if name: prof["name"] = name
    await db.kv_set(f"profile:{user_id}", prof)


async def record_message(user) -> list:
    await db.record_message(user.id, user.first_name or "", user.username or "")
    await update_profile_activity(user.id, user.username or "", user.first_name or "")
    await db.add_xp(user.id, XP_PER_MESSAGE)
    return await check_achievements(user.id)


async def top_by_period(period: str, limit: int = 10, vip_only: bool = False):
    now = time.time()
    if period == "day": start = now - 86400
    elif period == "week": start = now - 7 * 86400
    elif period == "month": start = now - 30 * 86400
    else: start = 0
    merged = {}
    rows = await db.all_stats()
    vip_ids = {v["user_id"] for v in await db.all_vip()} if vip_only else None
    for row in rows:
        uid = row["user_id"]
        if vip_only and uid not in vip_ids:
            continue
        msgs = json.loads(row.get("messages") or "[]")
        count = sum(1 for t in msgs if t >= start)
        if count <= 0:
            continue
        username = (row.get("username") or "").lower()
        key = username if username else str(uid)
        if key in merged:
            merged[key]["count"] += count
        else:
            merged[key] = {"count": count, "name": row.get("name", ""), "username": username, "uid": uid}
    result = [(v["count"], v["name"], v["username"], v["uid"]) for v in merged.values()]
    result.sort(reverse=True)
    return result[:limit]


# ================= ГРАФИК =================
def _build_graph(msgs: list[float], days: int = 60) -> io.BytesIO:
    now = time.time()
    by_day = {}
    for t in msgs:
        key = time.strftime("%Y-%m-%d", time.localtime(t))
        by_day[key] = by_day.get(key, 0) + 1
    dates, values = [], []
    for i in range(days - 1, -1, -1):
        d = time.strftime("%Y-%m-%d", time.localtime(now - i * 86400))
        dates.append(datetime.strptime(d, "%Y-%m-%d"))
        values.append(by_day.get(d, 0))
    fig, ax = plt.subplots(figsize=(8, 3.5), dpi=120)
    fig.patch.set_facecolor("white"); ax.set_facecolor("white")
    max_val = max(values) if values else 1
    colors = []
    for v in values:
        if v == 0: colors.append("#dcdcdc")
        elif v >= max_val * 0.7: colors.append("#f44336")
        elif v >= max_val * 0.4: colors.append("#ffc107")
        else: colors.append("#c5e05a")
    ax.bar(range(len(values)), values, color=colors, width=0.8)
    ax.set_title("Статистика активности", fontsize=11, color="#555555", pad=10)
    ax.spines["top"].set_visible(False); ax.spines["left"].set_visible(False)
    ax.spines["right"].set_color("#cccccc"); ax.spines["bottom"].set_color("#cccccc")
    ax.tick_params(colors="#888888", labelsize=7)
    ax.yaxis.tick_right(); ax.set_ylabel("Сообщения", fontsize=7, color="#888888")
    ax.grid(axis="y", color="#eeeeee", linestyle="-", linewidth=0.5); ax.set_axisbelow(True)
    step = max(1, len(dates) // 8)
    xticks = list(range(0, len(dates), step))
    ax.set_xticks(xticks)
    ax.set_xticklabels([dates[i].strftime("%d.%m") for i in xticks], fontsize=7, color="#888888")
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return buf


async def generate_activity_graph(user_id: int, days: int = 60) -> io.BytesIO:
    msgs = await db.get_messages(user_id)
    return await asyncio.to_thread(_build_graph, msgs, days)


# ================= VIP =================
async def get_vip(user_id: int): return await db.get_vip(user_id)
async def is_vip(user_id: int) -> bool: return (await db.get_vip(user_id)) is not None


async def add_vip(user_id, level, name, days, mod_id, mod_name):
    if level not in VIP_LEVELS:
        level = DEFAULT_VIP
    await db.add_vip(user_id, level, name, days, mod_id, mod_name)


async def remove_vip(user_id: int) -> bool:
    if not await is_vip(user_id):
        return False
    await db.remove_vip(user_id)
    return True


def get_vip_level_info(vip):
    if not vip:
        return None
    return VIP_LEVELS.get(vip.get("level", DEFAULT_VIP), VIP_LEVELS[DEFAULT_VIP])


def format_time_left(expires: int) -> str:
    if not expires:
        return "♾ <b>Навсегда</b>"
    left = expires - time.time()
    if left <= 0:
        return "⌛ <b>Истёк</b>"
    days = int(left // 86400); hours = int((left % 86400) // 3600); minutes = int((left % 3600) // 60)
    parts = []
    if days > 0: parts.append(f"<b>{days}</b> дн.")
    if hours > 0: parts.append(f"<b>{hours}</b> ч.")
    if minutes > 0 and days == 0: parts.append(f"<b>{minutes}</b> мин.")
    return "⏳ " + " ".join(parts) if parts else "⏳ <b>0</b> мин."


async def format_vip_card(user_id: int, username: str = "", first_name: str = "") -> str:
    vip = await get_vip(user_id)
    if not vip:
        return ""
    info = get_vip_level_info(vip)
    name = vip.get("name") or first_name or username or f"ID {user_id}"
    msgs = await db.get_messages(user_id)
    now = time.time()
    msg_total = len(msgs)
    msgs_day = sum(1 for t in msgs if now - t <= 86400)
    msgs_week = sum(1 for t in msgs if now - t <= 7 * 86400)
    msgs_month = sum(1 for t in msgs if now - t <= 30 * 86400)
    warns_count = await db.count_warns(user_id)
    since = time.strftime("%d.%m.%Y", time.localtime(vip.get("since", 0)))
    expires = vip.get("expires", 0)
    expires_str = time.strftime("%d.%m.%Y", time.localtime(expires)) if expires else "♾"
    time_left = format_time_left(expires)
    lvl = 0
    if user_id == MAIN_ADMIN: lvl = 6
    elif username:
        mi = await get_mod_info(username)
        if mi: lvl = int(mi.get("level", 0))
    rank_line = RANKS.get(lvl, "👤 Пользователь")
    if expires and vip.get("since"):
        total = expires - vip["since"]; passed = now - vip["since"]
        pct = max(0, min(100, int(passed / total * 100))) if total > 0 else 100
        filled = pct // 10; bar = "█" * filled + "░" * (10 - filled)
        progress_line = f"`{bar}` <b>{pct}%</b>"
    else:
        progress_line = "`██████████` <b>100%</b>"
    username_str = f"@{html.quote(username)}" if username else "—"
    extra = await db.kv_get(f"vip_extra:{user_id}", {})
    title = extra.get("title") or "—"
    title_line = f"\n🏷 <b>Титул:</b> {html.quote(title)}" if title != "—" else ""
    return (
        f"💎 <b>YAMI VIP</b>\n\n👤 <b>{html.quote(name)}</b>\n"
        f"📛 {username_str} • 🆔 <code>{user_id}</code>\n\n"
        f"🎖 <b>Статус:</b> {info['emoji']} {info['name']}\n"
        f"👑 <b>Ранг:</b> {rank_line}{title_line}\n\n"
        f"⏰ <b>Срок действия:</b>\n📅 Выдан: {since}\n📅 До: {expires_str}\n{time_left}\n{progress_line}\n\n"
        f"💬 <b>Активность:</b>\n📊 Всего: {msg_total}\n"
        f"📅 День: {msgs_day} • 📆 Неделя: {msgs_week} • 🗓 Месяц: {msgs_month}\n\n"
        f"📝 <b>Варнов:</b> {warns_count}\n"
        f"👮 <b>Выдал VIP:</b> {html.quote(vip.get('mod_name') or '—')}\n\n"
        f"✨ <i>Спасибо за поддержку YAMI!</i>"
    )


async def set_nick_emoji(user_id: int, mode: str):
    extra = await db.kv_get(f"vip_extra:{user_id}", {})
    extra["nick_emoji"] = None if mode == "off" else mode
    await db.kv_set(f"vip_extra:{user_id}", extra)


async def get_rewards(user_id: int):
    total = len(await db.get_messages(user_id))
    vip = await is_vip(user_id)
    warns = await db.count_warns(user_id)
    rewards = []
    if total >= 10: rewards.append(("🟢", "Первые 10 сообщений"))
    if total >= 100: rewards.append(("🥇", "100 сообщений"))
    if total >= 500: rewards.append(("🏅", "500 сообщений"))
    if total >= 1000: rewards.append(("🏆", "1000 сообщений"))
    if total >= 5000: rewards.append(("👑", "5000 сообщений — Легенда"))
    if vip: rewards.append(("💎", "VIP-статус"))
    if warns == 0 and total >= 50: rewards.append(("🛡️", "Чистая репутация"))
    return rewards


# ================= КРУЖКИ / ЗАКЛАДКИ =================
async def create_circle(name: str, owner_id: int, desc: str = "") -> bool:
    circles = await db.kv_get("circles", {})
    key = name.strip().lower()[:20]
    if key in circles:
        return False
    circles[key] = {"owner": owner_id, "desc": desc[:100], "members": [owner_id], "created": time.time()}
    await db.kv_set("circles", circles)
    return True


async def join_circle(name: str, user_id: int) -> bool:
    circles = await db.kv_get("circles", {})
    key = name.strip().lower()
    if key not in circles:
        return False
    if user_id not in circles[key]["members"]:
        circles[key]["members"].append(user_id)
        await db.kv_set("circles", circles)
    return True


async def leave_circle(name: str, user_id: int) -> bool:
    circles = await db.kv_get("circles", {})
    key = name.strip().lower()
    if key in circles and user_id in circles[key]["members"]:
        circles[key]["members"].remove(user_id)
        await db.kv_set("circles", circles)
        return True
    return False


async def add_bookmark(user_id: int, text: str):
    bms = await db.kv_get(f"bookmarks:{user_id}", [])
    bms.append({"text": text[:200], "time": time.time()})
    await db.kv_set(f"bookmarks:{user_id}", bms[-50:])


# ================= МУТ =================
async def mute_user(chat_id: int, user_id: int, seconds: int) -> bool:
    until = int(time.time()) + max(60, seconds)
    try:
        await bot.restrict_chat_member(
            chat_id, user_id,
            permissions=ChatPermissions(can_send_messages=False),
            until_date=until,
        )
        return True
    except Exception as e:
        logger.warning("mute error: %s", e)
        return False


async def unmute_user(chat_id: int, user_id: int) -> bool:
    try:
        await bot.restrict_chat_member(
            chat_id, user_id,
            permissions=ChatPermissions(
                can_send_messages=True, can_send_media_messages=True,
                can_send_other_messages=True, can_add_web_page_previews=True,
            ),
        )
        return True
    except Exception as e:
        logger.warning("unmute error: %s", e)
        return False


# ================= АВТОЗАДАЧИ =================
async def auto_remove_warns_task():
    while True:
        try:
            await db.auto_remove_old_warns(WARN_AUTO_REMOVE_DAYS)
        except Exception as e:
            logger.warning("[AUTO-WARN] %s", e)
        await asyncio.sleep(600)


async def auto_remove_vip_task():
    while True:
        try:
            await db.auto_remove_expired_vip()
        except Exception as e:
            logger.warning("[AUTO-VIP] %s", e)
        await asyncio.sleep(3600)


async def cleanup_pending_reply_task():
    while True:
        now = time.time()
        for mod_id in list(pending_reply.keys()):
            _, ts = pending_reply[mod_id]
            if now - ts > REPLY_TIMEOUT:
                pending_reply.pop(mod_id, None)
        await asyncio.sleep(120)


async def check_auto_vip(user, chat_id: int = None):
    if not AUTO_VIP_ENABLED:
        return
    if await is_vip(user.id):
        return
    if await db.auto_vip_given(user.id):
        return
    msgs = await db.get_messages(user.id)
    if len(msgs) < AUTO_VIP_MESSAGES:
        return
    name = user.first_name or user.username or f"ID {user.id}"
    await db.add_vip(user.id, AUTO_VIP_LEVEL, name, AUTO_VIP_DAYS, bot.id, "🎁 Авто-VIP")
    await db.mark_auto_vip(user.id)
    info = VIP_LEVELS.get(AUTO_VIP_LEVEL, VIP_LEVELS[DEFAULT_VIP])
    if chat_id:
        try:
            await bot.send_message(
                chat_id,
                f"🎉 <b>ПОЗДРАВЛЯЕМ!</b>\n\n"
                f"👤 <b>{html.quote(name)}</b> достиг <b>{AUTO_VIP_MESSAGES}</b> сообщений!\n\n"
                f"{info['emoji']} <b>VIP {info['name']}</b> на <b>{AUTO_VIP_DAYS} дн.</b>\n"
                f"📋 Карточка: <code>/myvip</code>",
            )
        except Exception:
            pass
    try:
        await bot.send_message(
            user.id,
            f"🎉 <b>Ты получил VIP!</b>\n\nЗа <b>{AUTO_VIP_MESSAGES}</b> сообщений в чате YAMI\n"
            f"тебе выдан {info['emoji']} <b>VIP {info['name']}</b> на <b>{AUTO_VIP_DAYS} дн.</b>\n"
            f"📋 Проверь: /myvip",
        )
    except Exception:
        pass


async def handle_spam(message: Message) -> bool:
    if not ANTISPAM_ENABLED:
        return False
    user_id = message.from_user.id
    if await is_mod(message.from_user) or await is_vip(user_id):
        return False
    now = time.time()
    timestamps = SPAM_TRACK.get(user_id, [])
    timestamps = [t for t in timestamps if now - t <= SPAM_WINDOW]
    timestamps.append(now)
    SPAM_TRACK[user_id] = timestamps
    if len(timestamps) > SPAM_LIMIT:
        count = await db.add_warn(user_id, "Спам", 0, "🛡️ Антиспам")
        if count >= SPAM_WARNS_TO_MUTE:
            ok = await mute_user(message.chat.id, user_id, SPAM_MUTE_SECONDS)
            await db.clear_warns(user_id)
            if ok:
                await message.answer(
                    f"🔇 {html.quote(message.from_user.first_name)} замучен на 1 час за спам."
                )
        else:
            await message.answer(
                f"⚠️ {html.quote(message.from_user.first_name)}, не спамь! Варн {count}/{SPAM_WARNS_TO_MUTE}."
            )
        SPAM_TRACK[user_id] = []
        return True
    return False


# ================= МЕНЮ =================
def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📦 APK OBB", url=CHANNEL),
         InlineKeyboardButton(text="💬 Чатик", url=CHAT)],
        [InlineKeyboardButton(text="📚 Туториалы", url=TUTORIALS),
         InlineKeyboardButton(text="🎮 Приватный софт", url=PRIVATE_SOFT)],
        [InlineKeyboardButton(text="💎 VIP", callback_data="vip_menu"),
         InlineKeyboardButton(text="💡 Предложение", callback_data="suggest")],
        [InlineKeyboardButton(text="⚙️ Настройки", callback_data="settings"),
         InlineKeyboardButton(text="👑 Владелец", url=OWNER)],
        [InlineKeyboardButton(text="🛡️ Менеджер", url=MANAGER)],
    ])


def settings_menu():
    st = "🟢 ВКЛ" if ANTISPAM_ENABLED else "🔴 ВЫКЛ"
    lk = "🟢 ВКЛ" if LINK_FILTER_ENABLED else "🔴 ВЫКЛ"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"🛡 Антиспам: {st}", callback_data="toggle_antispam")],
        [InlineKeyboardButton(text=f"🔗 Фильтр ссылок: {lk}", callback_data="toggle_link")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_menu")],
    ])


def vip_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💎 Мой VIP", callback_data="vip_my"),
         InlineKeyboardButton(text="👥 Все VIP", callback_data="vip_list")],
        [InlineKeyboardButton(text="🏆 VIP-топ", callback_data="vip_top")],
        [InlineKeyboardButton(text="📖 О VIP", callback_data="vip_info")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_menu")],
    ])


def region_menu(region: str):
    files = FILES[region]
    buttons, row = [], []
    for name, url in files.items():
        row.append(InlineKeyboardButton(text=f"📥 {region} {name}", url=url))
        if len(row) == 2:
            buttons.append(row); row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton(text="◀️ Все версии", callback_data="versions_menu")])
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
        [InlineKeyboardButton(text="📦 KR OBB", callback_data="kr_obb")],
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


FAQ = {
    "как установить": "📦 <b>Как установить APK + OBB:</b>\n\n1️⃣ Скачай APK и OBB\n2️⃣ Установи APK\n3️⃣ Распакуй OBB в <code>Android/obb/</code>\n4️⃣ Запусти игру\n\n🎬 Видео: " + TUTORIALS,
    "как скачать": "📥 Все версии в закрепе канала:\n" + CHANNEL,
    "где скачать": "📥 Все версии в закрепе канала:\n" + CHANNEL,
    "не работает": "⚠️ <b>Проверь:</b>\n\n• OBB в <code>Android/obb/</code>\n• Версия APK = версии OBB\n• Достаточно места\n\nНе помогло? " + CHAT,
    "вылетает": "⚠️ Попробуй переустановить APK и заново распаковать OBB. Если не помогло — напиши в чат: " + CHAT,
    "лагает": "📱 Попробуй снизить настройки графики, закрыть фоновые приложения или перезагрузить телефон.",
    "ошибка": "⚠️ Проверь, что APK и OBB одной версии, и OBB лежит в правильной папке. Подробнее: " + TUTORIALS,
    "черный экран": "⚫ Проверь OBB — чаще всего проблема в неправильной папке или несовпадении версий.",
    "обновление": "🆕 Все новые версии выходят в канале: " + CHANNEL,
    "версия": "📱 Список версий: /versions или напиши <code>!гл</code>, <code>!вн</code>, <code>!кр</code>, <code>!лайт</code>, <code>!тв</code>",
    "приватный софт": "🎮 Приватный софт: " + PRIVATE_SOFT,
    "туториалы": "📚 Туториалы: " + TUTORIALS,
    "чат": "💬 Чатик: " + CHAT,
    "менеджер": "🛡️ Менеджер: @TTBUBLIKI",
    "владелец": "👑 Владелец: @yami_owner",
    "правила": "📜 Правила: /rules",
    "помощь": "❓ Помощь: /help",
    "контакты": "📞 Контакты: /contacts",
    "поддержка": "🛡️ Поддержка: @TTBUBLIKI",
    "реклама": "📢 По рекламе писать: @yami_owner",
    "бан": "🚫 Если тебя забанили — напиши @TTBUBLIKI",
    "разбан": "🚫 По разбану писать: @TTBUBLIKI",
    "аккаунт": "🔐 Вопросы по аккаунту — в чат: " + CHAT,
    "донат": "💰 Донат/поддержка — писать @yami_owner",
    "обб": "📦 OBB-файлы есть в постах с версиями. Например, KR: <code>!кр</code>",
    "апк": "📦 APK-файлы есть в постах с версиями. Напиши <code>!гл</code>, <code>!вн</code>, <code>!кр</code>, <code>!лайт</code>, <code>!тв</code>",
    "пку": "📱 PUBG KR (Корея/Япония) — напиши <code>!кр</code>",
    "корея": "🇰🇷 KR — напиши <code>!кр</code>",
    "вьетнам": "🇻🇳 VN — напиши <code>!вн</code>",
    "глобал": "🌎 GL — напиши <code>!гл</code>",
    "лайт": "🌍 LIGHT — напиши <code>!лайт</code>",
    "тайвань": "🌏 TW — напиши <code>!тв</code>",
    "видео": "🎬 Видео-инструкции: /video",
    "туториал видео": "🎬 Видео: /video",
    "предложение": "💡 Отправь предложение: /предложение &lt;текст&gt;",
    "улучшение": "💡 Идеи по улучшению: /предложение &lt;текст&gt;",
}


# ================= РАЗРЕШЕНИЕ ЦЕЛИ =================
async def _resolve_target(message: Message, allow_self: bool = False):
    if message.reply_to_message:
        target = message.reply_to_message.from_user
        parts = message.text.split(maxsplit=1)
        reason = parts[1].strip() if len(parts) > 1 else None
        return target.id, target.username or target.first_name, reason
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        if allow_self:
            return (message.from_user.id,
                    message.from_user.username or message.from_user.first_name, None)
        await message.answer("⚠️ Ответь на сообщение, укажи @username или ID.")
        return None, None, None
    arg = parts[1].strip()
    reason = parts[2].strip() if len(parts) > 2 else None
    if arg.isdigit():
        return int(arg), f"ID {arg}", reason
    if arg.startswith("@"):
        username = arg[1:].lower()
        found = await find_id_by_username(username)
        if found:
            return found, f"@{username}", reason
        await message.answer("⚠️ Пользователь не найден.")
        return None, None, None
    await message.answer("⚠️ Укажи @username или ID, либо ответь на сообщение.")
    return None, None, None


# ================= КОМАНДЫ: СТАРТ / ХЕЛП =================
@dp.message(Command("start"))
async def cmd_start(message: Message):
    if message.chat.type == "channel":
        return
    not_subbed = await check_subscriptions(message.from_user.id)
    if not_subbed:
        await message.answer("🔒 <b>Для доступа нужно подписаться на каналы:</b>",
                             reply_markup=sub_keyboard(not_subbed))
        return
    vip = await get_vip(message.from_user.id)
    vip_line = ""
    if vip:
        info = get_vip_level_info(vip)
        vip_line = f"\n{info['emoji']} <b>VIP {info['name']}</b>"
    lvl_xp = await get_level_xp(message.from_user.id)
    await message.answer(
        f"🛡️ <b>YAMI SUPPORT</b>\n\n👋 Привет, <b>{html.quote(message.from_user.first_name)}</b>!{vip_line}\n\n"
        f"📊 <b>Уровень:</b> {lvl_xp}\nЯ <b>Yami Support</b> — официальный помощник.\n\n"
        f"📦 <b>APK и OBB:</b> <code>!гл</code> <code>!вн</code> <code>!кр</code> <code>!лайт</code> <code>!тв</code>\n"
        f"📚 <b>Инструкции:</b> «как установить»\n❓ <b>Вопросы:</b> в личке боту\n"
        f"💡 <b>Предложения:</b> /предложение\n🏆 <b>Топ:</b> /топ день | неделя | месяц\n"
        f"🚫 <b>Автомуть 18+:</b> /автомуть вкл / выкл\n⚠️ <b>Варны:</b> /warn /unwarn /warns\n"
        f"💎 <b>VIP:</b> /myvip /viplist /viptop\n\n👇 Выбирай раздел ниже",
        reply_markup=main_menu(),
    )


@dp.message(Command("help", "помощь"))
async def cmd_help(message: Message):
    if message.chat.type == "channel":
        return
    await message.answer(
        f"❓ <b>Помощь</b>\n\n📦 <b>Поиск файлов:</b>\n"
        f"• <code>!гл</code> — глобальная версия\n• <code>!вн</code> — Вьетнам\n"
        f"• <code>!кр</code> — Корея/Япония\n• <code>!лайт</code> — лёгкая версия\n• <code>!тв</code> — Тайвань\n\n"
        f"📱 <b>Все версии:</b> /versions\n📚 <b>Инструкции:</b> /video\n"
        f"💡 <b>Предложение:</b> /предложение\n🏆 <b>Топ:</b> /топ день, /топ неделя, /топ месяц\n"
        f"🚫 <b>Автомуть 18+:</b> /автомуть вкл/выкл\n"
        f"⚠️ <b>Варны:</b> /warn, /unwarn, /warns, /варнлист\n"
        f"💎 <b>VIP:</b> /vip, /unvip, /myvip, /viplist, /viptop\n"
        f"📊 <b>Профиль:</b> /profile (или «Кто я»)\n🎮 <b>XP и уровень:</b> /xp\n"
        f"🏆 <b>Достижения:</b> /achievements\n🏅 <b>Бейджи:</b> /badges\n"
        f"👤 <b>Публичный профиль:</b> /u @user\n⚔️ <b>Сравнение:</b> /compare @user1 @user2\n"
        f"👥 <b>Кружки:</b> /circle\n🔖 <b>Закладки:</b> /bookmark\n"
        f"✨ <b>Привилегии:</b> /привилегии\n📖 <b>Все команды:</b> /команды\n"
        f"👮 <b>Модераторы:</b> /модераторы\n📞 <b>Контакты:</b> /contacts\n"
        f"📜 <b>Правила:</b> /rules\n\n❓ Не понял вопрос? Напиши обычными словами — передам админам.",
        reply_markup=main_menu(),
    )


@dp.message(Command("команды", "commands", "cmd"))
async def cmd_commands(message: Message):
    if message.chat.type == "channel":
        return
    lvl = await get_level(message.from_user)
    text = (
        f"📖 <b>Все команды</b>\n\n🌐 <b>Общие:</b>\n"
        f"• /start /help /команды\n• /versions /video /contacts /faq /rules /info /ping\n"
        f"• /топ [день|неделя|месяц]\n• /предложение /предложения\n• /вопросы /модераторы\n"
        f"• /warns /варнлист @user\n• /profile /xp /achievements /badges\n"
        f"• /u @user — публичный профиль\n• /compare @user1 @user2 — сравнение\n"
        f"• /rewards /привилегии\n• /circle /bookmarks\n• /rep + / - (в reply)\n"
        f"• /myvip /viplist /viptop\n• /mrp /vipnick (VIP)\n\n"
        f"📦 <b>Поиск файлов:</b>\n• <code>!гл</code> <code>!вн</code> <code>!кр</code> <code>!лайт</code> <code>!тв</code> <code>!видео</code>\n"
    )
    if lvl >= 1:
        text += "\n🍀 <b>Уровень 1+:</b>\n• /mods\n• /антиспам вкл/выкл\n• /автомуть вкл/выкл\n"
    if lvl >= 2:
        text += "\n🌟 <b>Уровень 2+:</b>\n• /warn @user причина\n• /unwarn @user\n• /mute @user\n• /unmute @user\n"
    if lvl >= 3:
        text += "\n⚡ <b>Уровень 3+:</b>\n• /бан @user\n• /разбан @user\n• /кик @user\n"
    if lvl >= 4:
        text += "\n🔥 <b>Уровень 4+:</b>\n• /addmod @user [1-5] [Имя]\n• /delmod @user\n• /хелпер /модератор /старший\n• /clearwarns @user\n• /vip @user [дней] [уровень]\n• /unvip @user\n• /badge @user текст\n• /unbadge @user текст\n"
    if lvl >= 5:
        text += "\n💎 <b>Уровень 5+:</b>\n• /заместитель @user\n• /setrules &lt;текст&gt;\n• /setwelcome &lt;текст&gt;\n"
    if lvl >= 6:
        text += "\n👑 <b>Уровень 6:</b> все команды\n"
    text += (
        f"\n🎯 <b>Твой уровень модератора:</b> {RANKS.get(lvl, 'Пользователь')} (ур. {lvl})\n"
        f"📊 <b>Твой XP-уровень:</b> {await get_level_xp(message.from_user.id)}\n"
        f"🎁 <b>Авто-VIP:</b> {AUTO_VIP_MESSAGES} сообщений = VIP на {AUTO_VIP_DAYS} дн."
    )
    await message.answer(text)


# ================= XP С АНИМАЦИЕЙ =================
@dp.message(Command("xp", "уровень", "lvl"))
async def cmd_xp(message: Message):
    if message.chat.type == "channel":
        return
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    lvl, cur, need, pct = await get_level_progress(target.id)
    xp = await get_xp(target.id)
    try:
        msg = await message.answer(
            f"📊 <b>XP и уровень</b>\n\n👤 <b>{html.quote(target.first_name)}</b>\n\n"
            f"🎯 <b>Уровень:</b> {lvl}/{MAX_LEVEL}\n📈 <b>XP:</b> {xp}\n"
            f"📊 <b>Прогресс:</b> {cur}/{need} (0%)\n`{format_xp_bar(0)}`\n\n"
            f"💬 <b>За сообщение:</b> +{XP_PER_MESSAGE} XP",
        )
    except Exception:
        return
    steps = 5
    for i in range(1, steps + 1):
        await asyncio.sleep(0.3)
        cur_pct = int(pct * i / steps)
        try:
            await msg.edit_text(
                f"📊 <b>XP и уровень</b>\n\n👤 <b>{html.quote(target.first_name)}</b>\n\n"
                f"🎯 <b>Уровень:</b> {lvl}/{MAX_LEVEL}\n📈 <b>XP:</b> {xp}\n"
                f"📊 <b>Прогресс:</b> {cur}/{need} ({cur_pct}%)\n`{format_xp_bar(cur_pct)}`\n\n"
                f"💬 <b>За сообщение:</b> +{XP_PER_MESSAGE} XP",
            )
        except Exception:
            break


# ================= ДОСТИЖЕНИЯ / БЕЙДЖИ =================
@dp.message(Command("achievements", "ачивки", "достижения"))
async def cmd_achievements(message: Message):
    if message.chat.type == "channel":
        return
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    await check_achievements(target.id)
    await message.answer(await format_achievements(target.id))


@dp.message(Command("badges", "бейджи"))
async def cmd_badges(message: Message):
    if message.chat.type == "channel":
        return
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    await message.answer(await format_badges(target.id))


@dp.message(Command("badge", "бейдж"))
async def cmd_badge(message: Message):
    if message.chat.type == "channel":
        return
    if not await can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+.")
        return
    target_id, target_name, rest = await _resolve_target(message)
    if target_id is None:
        return
    if not rest:
        await message.answer("⚠️ Использование: /badge @user текст бейджа")
        return
    badge_text = rest[:50]
    if await add_badge(target_id, badge_text, message.from_user.id, message.from_user.first_name or "—"):
        await message.answer(f"🏅 Бейдж <b>{html.quote(badge_text)}</b> выдан {html.quote(str(target_name))}.")
    else:
        await message.answer("❌ Уже есть такой бейдж.")


@dp.message(Command("unbadge", "снятьбейдж"))
async def cmd_unbadge(message: Message):
    if message.chat.type == "channel":
        return
    if not await can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+.")
        return
    target_id, target_name, rest = await _resolve_target(message)
    if target_id is None:
        return
    if not rest:
        await message.answer("⚠️ Использование: /unbadge @user текст бейджа")
        return
    badge_text = rest[:50]
    if await remove_badge(target_id, badge_text):
        await message.answer(f"✅ Бейдж снят с {html.quote(str(target_name))}.")
    else:
        await message.answer("❌ Такого бейджа нет.")


# ================= ПУБЛИЧНЫЙ ПРОФИЛЬ / СРАВНЕНИЕ =================
@dp.message(Command("u", "user", "юзер"))
async def cmd_public_profile(message: Message):
    if message.chat.type == "channel":
        return
    target_id = target_name = None
    if message.reply_to_message:
        t = message.reply_to_message.from_user
        target_id, target_name = t.id, t.first_name
    else:
        parts = message.text.split(maxsplit=1)
        if len(parts) < 2:
            await message.answer("⚠️ Использование: /u @username")
            return
        arg = parts[1].strip()
        if arg.startswith("@"):
            username = arg[1:].lower()
            found = await find_id_by_username(username)
            if not found:
                await message.answer("⚠️ Пользователь не найден.")
                return
            target_id, target_name = found, f"@{username}"
        elif arg.isdigit():
            target_id, target_name = int(arg), f"ID {arg}"
        else:
            await message.answer("⚠️ Укажи @username или ID.")
            return
    prof = await get_profile(target_id)
    total = len(await db.get_messages(target_id))
    lvl_xp = await get_level_xp(target_id)
    vip = await get_vip(target_id)
    vip_line = ""
    if vip:
        info = get_vip_level_info(vip)
        vip_line = f"\n{info['emoji']} <b>VIP {info['name']}</b>"
    rep = prof.get("reputation", 0)
    badges = await get_badges(target_id)
    badges_line = ""
    if badges:
        badges_line = "\n🏅 <b>Бейджи:</b> " + ", ".join(html.quote(b["badge"]) for b in badges)
    ach_count = len(await db.get_achievements(target_id))
    await message.answer(
        f"👤 <b>Публичный профиль</b>\n\n<b>{html.quote(target_name or str(target_id))}</b>\n🆔 <code>{target_id}</code>\n\n"
        f"📊 <b>Уровень:</b> {lvl_xp}\n⭐ <b>Репутация:</b> {rep}\n💬 <b>Сообщений:</b> {total}"
        f"{vip_line}{badges_line}\n🏆 <b>Достижений:</b> {ach_count}\n\n📋 Подробнее: <code>/profile</code>"
    )


@dp.message(Command("compare", "сравнить", "vs"))
async def cmd_compare(message: Message):
    if message.chat.type == "channel":
        return
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        await message.answer("⚠️ Использование: <code>/compare @user1 @user2</code>")
        return
    user1_id = user2_id = None
    user1_name = user2_name = None
    if message.reply_to_message:
        t = message.reply_to_message.from_user
        user2_id, user2_name = t.id, t.first_name
        arg = parts[1].strip()
        if arg.startswith("@"):
            u1 = await find_id_by_username(arg[1:].lower())
            if u1:
                user1_id, user1_name = u1, arg
        elif arg.isdigit():
            user1_id, user1_name = int(arg), f"ID {arg}"
    else:
        arg1 = parts[1].strip().lstrip("@").lower()
        arg2 = parts[2].strip().lstrip("@").lower()
        u1 = await find_id_by_username(arg1)
        u2 = await find_id_by_username(arg2)
        if u1: user1_id, user1_name = u1, f"@{arg1}"
        if u2: user2_id, user2_name = u2, f"@{arg2}"
    if not user1_id or not user2_id:
        await message.answer("⚠️ Не могу найти обоих пользователей.")
        return

    async def get_stats(uid):
        return {
            "msgs": len(await db.get_messages(uid)),
            "lvl": await get_level_xp(uid),
            "rep": (await get_profile(uid)).get("reputation", 0),
            "warns": await db.count_warns(uid),
            "ach": len(await db.get_achievements(uid)),
            "vip": await is_vip(uid),
        }
    s1 = await get_stats(user1_id)
    s2 = await get_stats(user2_id)

    def cmp_line(label, v1, v2):
        if v1 > v2: winner = "🟢 " + html.quote(user1_name or "U1")
        elif v2 > v1: winner = "🟢 " + html.quote(user2_name or "U2")
        else: winner = "🤝 Ничья"
        return f"{label}: <b>{v1}</b> vs <b>{v2}</b> → {winner}\n"

    text = f"⚔️ <b>Сравнение профилей</b>\n\n"
    text += f"👤 <b>1:</b> {html.quote(user1_name or str(user1_id))}\n"
    text += f"👤 <b>2:</b> {html.quote(user2_name or str(user2_id))}\n\n"
    text += cmp_line("💬 Сообщений", s1["msgs"], s2["msgs"])
    text += cmp_line("📊 Уровень", s1["lvl"], s2["lvl"])
    text += cmp_line("⭐ Репутация", s1["rep"], s2["rep"])
    text += cmp_line("💎 VIP", "Да" if s1["vip"] else "Нет", "Да" if s2["vip"] else "Нет")
    text += cmp_line("🏆 Достижений", s1["ach"], s2["ach"])
    text += cmp_line("📝 Варнов", s1["warns"], s2["warns"])
    await message.answer(text)


# ================= ПРОФИЛЬ =================
@dp.message(Command("profile", "ктоя", "профиль"))
async def cmd_profile(message: Message):
    if message.chat.type == "channel":
        return
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    prof = await get_profile(target.id)
    msgs = await db.get_messages(target.id)
    now = time.time()
    total_msgs = len(msgs)
    msgs_today = sum(1 for t in msgs if now - t <= 86400)
    msgs_week = sum(1 for t in msgs if now - t <= 7 * 86400)
    msgs_month = sum(1 for t in msgs if now - t <= 30 * 86400)
    first_seen = prof.get("first_seen", now)
    first_str = time.strftime("%d.%m.%Y", time.localtime(first_seen))
    days_in_chat = max(1, int((now - first_seen) / 86400))
    years_in = days_in_chat // 365
    months_in = (days_in_chat % 365) // 30
    lvl_xp, _, _, _ = await get_level_progress(target.id)
    vip = await get_vip(target.id)
    lvl_mod = await get_level(target)
    rank = RANKS.get(lvl_mod, "👤 Пользователь")
    try:
        graph_buf = await generate_activity_graph(target.id, days=60)
        graph_file = BufferedInputFile(graph_buf.read(), filename=f"graph_{target.id}.png")
    except Exception as e:
        logger.warning("graph error: %s", e)
        graph_file = None
    vip_line = ""
    if vip:
        info = get_vip_level_info(vip)
        vip_line = f"\n{info['emoji']} VIP: <b>{info['name']}</b>"
    caption = (
        f"<b>Это {html.quote(target.first_name)}</b>\n🕐 В чате с: {first_str}\n"
        f"🎖 Статус: {rank}{vip_line}\n"
        f"📊 Активность (день|нед|мес|всего): <b>{msgs_today} | {msgs_week} | {msgs_month} | {total_msgs}</b>\n"
        f"⭐ Звёздность: [{lvl_xp}] Уровень ({await get_xp(target.id)} XP)\n"
        f"🏠 В чате: {years_in} г. {months_in} мес. ({days_in_chat} дн.)\n\n"
        f"<i>• описание раздела «анкета» •</i>"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📖 Описание", callback_data=f"prof_desc_{target.id}"),
         InlineKeyboardButton(text="🏆 Награды", callback_data=f"prof_rewards_{target.id}")],
        [InlineKeyboardButton(text="🏆 Достижения", callback_data=f"prof_ach_{target.id}"),
         InlineKeyboardButton(text="🏅 Бейджи", callback_data=f"prof_badges_{target.id}")],
    ])
    if graph_file:
        await message.answer_photo(graph_file, caption=caption, reply_markup=kb)
    else:
        await message.answer(caption, reply_markup=kb)


@dp.callback_query(F.data.startswith("prof_"))
async def cb_profile_buttons(callback: CallbackQuery):
    parts = callback.data.split("_")
    action = parts[1]
    target_id = int(parts[2])
    if action == "desc":
        await callback.answer()
        prof = await get_profile(target_id)
        desc = prof.get("desc") or "<i>Описание пока не заполнено.</i>"
        await callback.message.answer(
            f"📖 <b>Описание профиля</b>\n\n👤 <b>{html.quote(callback.from_user.first_name)}</b>\n📝 {desc}\n\n✏️ Заполнить: <code>/setdesc текст</code>"
        )
    elif action == "rewards":
        await callback.answer()
        rewards = await get_rewards(target_id)
        text = "🏆 <b>Награды</b>\n\n"
        text += "📭 Пока нет наград. Активничай!" if not rewards else "\n".join(f"{e} {n}" for e, n in rewards)
        await callback.message.answer(text)
    elif action == "ach":
        await callback.answer()
        await check_achievements(target_id)
        await callback.message.answer(await format_achievements(target_id))
    elif action == "badges":
        await callback.answer()
        await callback.message.answer(await format_badges(target_id))


# ================= ОСТАЛЬНЫЕ КОМАНДЫ =================
@dp.message(Command("setdesc", "описание"))
async def cmd_setdesc(message: Message):
    if message.chat.type == "channel":
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Использование: /setdesc <текст>")
        return
    prof = await get_profile(message.from_user.id)
    prof["desc"] = html.quote(parts[1].strip()[:200])
    await db.kv_set(f"profile:{message.from_user.id}", prof)
    await message.answer("✅ Описание профиля обновлено.")


@dp.message(Command("rep", "репутация"))
async def cmd_rep(message: Message):
    if message.chat.type == "channel":
        return
    if not message.reply_to_message:
        await message.answer("⚠️ Ответь на сообщение пользователя: /rep + или /rep -")
        return
    target = message.reply_to_message.from_user
    if target.id == message.from_user.id:
        await message.answer("❌ Нельзя менять репутацию самому себе.")
        return
    parts = message.text.split()
    if len(parts) < 2 or parts[1] not in ("+", "-"):
        await message.answer("Использование: /rep + или /rep -")
        return
    prof = await get_profile(target.id)
    prof["reputation"] = prof.get("reputation", 0) + (1 if parts[1] == "+" else -1)
    await db.kv_set(f"profile:{target.id}", prof)
    sign = "+1" if parts[1] == "+" else "-1"
    emoji = "✨" if parts[1] == "+" else "💢"
    await message.answer(
        f"{emoji} <b>{sign} репутация</b> для {html.quote(target.first_name)}\n📊 Теперь: <b>{prof['reputation']}</b>"
    )


@dp.message(Command("rewards", "награды"))
async def cmd_rewards(message: Message):
    if message.chat.type == "channel":
        return
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    rewards = await get_rewards(target.id)
    text = f"🏆 <b>Награды {html.quote(target.first_name)}</b>\n\n"
    text += "📭 Пока нет наград. Активничай!" if not rewards else "\n".join(f"{e} {n}" for e, n in rewards)
    await message.answer(text)


@dp.message(Command("circle", "кружок"))
async def cmd_circle(message: Message):
    if message.chat.type == "channel":
        return
    parts = message.text.split(maxsplit=3)
    if len(parts) < 2:
        await message.answer(
            "👥 <b>Кружки</b>\n\n• <code>/circle список</code>\n• <code>/circle создать название</code>\n• <code>/circle вступить название</code>\n• <code>/circle выйти название</code>"
        )
        return
    action = parts[1].lower()
    if action in ("список", "list"):
        circles = await db.kv_get("circles", {})
        if not circles:
            await message.answer("📭 Кружков пока нет.")
            return
        text = "👥 <b>Все кружки</b>\n\n"
        for name, c in circles.items():
            text += f"• <b>{html.quote(name)}</b> — {len(c['members'])} участн.\n"
        await message.answer(text)
        return
    if action == "создать" and len(parts) > 2:
        name = parts[2].strip()
        desc = parts[3].strip() if len(parts) > 3 else ""
        if await create_circle(name, message.from_user.id, desc):
            await message.answer(f"✅ Кружок <b>{html.quote(name)}</b> создан.")
        else:
            await message.answer("❌ Кружок с таким названием уже есть.")
        return
    if action == "вступить" and len(parts) > 2:
        name = parts[2].strip()
        if await join_circle(name, message.from_user.id):
            await message.answer(f"✅ Ты вступил в кружок <b>{html.quote(name)}</b>.")
        else:
            await message.answer("❌ Кружок не найден.")
        return
    if action == "выйти" and len(parts) > 2:
        name = parts[2].strip()
        if await leave_circle(name, message.from_user.id):
            await message.answer(f"✅ Ты вышел из кружка <b>{html.quote(name)}</b>.")
        else:
            await message.answer("❌ Ты не в этом кружке.")
        return
    await message.answer("Использование: /circle список | создать | вступить | выйти")


@dp.message(Command("bookmark", "закладка"))
async def cmd_bookmark(message: Message):
    if message.chat.type == "channel":
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("🔖 Использование: /bookmark текст")
        return
    await add_bookmark(message.from_user.id, parts[1].strip())
    await message.answer("✅ Закладка добавлена.")


@dp.message(Command("bookmarks", "закладки"))
async def cmd_bookmarks(message: Message):
    if message.chat.type == "channel":
        return
    bms = await db.kv_get(f"bookmarks:{message.from_user.id}", [])
    if not bms:
        await message.answer("📭 Закладок пока нет.")
        return
    text = "📌 <b>Твои закладки</b>\n\n"
    for i, b in enumerate(bms[-20:], 1):
        t = time.strftime("%d.%m.%Y %H:%M", time.localtime(b["time"]))
        text += f"{i}. {t} — {html.quote(b['text'])}\n"
    await message.answer(text)


@dp.message(Command("privileges", "привилегии", "perks", "vipinfo", "вип"))
async def cmd_privileges(message: Message):
    if message.chat.type == "channel":
        return
    vip = await get_vip(message.from_user.id)
    if vip:
        info = get_vip_level_info(vip)
        status = f"✅ У тебя есть VIP: {info['emoji']} <b>{info['name']}</b>"
    else:
        status = "❌ У тебя нет VIP-статуса"
    await message.answer(
        f"💎 <b>VIP-привилегии Yami Support</b>\n\n<b>Твой статус:</b> {status}\n\n"
        f"🎁 <b>Что даёт VIP:</b>\n• 💎 Бейдж в чате и профиле\n• 🚫 Освобождение от фильтров (ссылки, капс, спам, 18+)\n"
        f"• 📋 Карточка /myvip\n• 🏆 VIP-топ /viptop\n• 📛 Титул /title\n"
        f"• 🔹 Личные РП-команды /mrp\n• ✨ Значок в нике /vipnick\n• ⚡ Приоритет в вопросах\n\n"
        f"🏆 <b>Уровни VIP:</b>\n🥉 Бронза\n🥈 Серебро\n🥇 Золото\n💎 Алмаз\n👑 Легенда\n\n"
        f"🎁 <b>Авто-VIP:</b> за <b>{AUTO_VIP_MESSAGES}</b> сообщений\n→ VIP Золото на <b>{AUTO_VIP_DAYS} дн.</b>\n\n"
        f"👮 <b>Выдают:</b> уровень 4+\n📌 <b>Команда:</b> <code>/vip @user [дней] [уровень]</code>"
    )


@dp.message(Command("vip"))
async def cmd_vip(message: Message):
    if message.chat.type == "channel":
        return
    if not await can_vip(message.from_user):
        await message.answer("❌ Только уровень 4+ может выдавать VIP.")
        return
    parts = message.text.split(maxsplit=3)
    target_id = target_name = days_arg = level_arg = None
    if message.reply_to_message:
        t = message.reply_to_message.from_user
        target_id = t.id
        target_name = t.first_name or t.username or f"ID {target_id}"
        if len(parts) > 1: days_arg = parts[1].strip()
        if len(parts) > 2: level_arg = parts[2].strip()
    else:
        if len(parts) < 2:
            await message.answer("⚠️ Использование: <code>/vip @username [дней] [уровень]</code>")
            return
        arg = parts[1].strip()
        if arg.isdigit():
            target_id, target_name = int(arg), f"ID {arg}"
        elif arg.startswith("@"):
            username = arg[1:].lower()
            found = await find_id_by_username(username)
            if not found:
                await message.answer("⚠️ Пользователь не найден.")
                return
            target_id, target_name = found, f"@{username}"
        else:
            await message.answer("⚠️ Укажи @username или ответь на сообщение.")
            return
        if len(parts) > 2: days_arg = parts[2].strip()
        if len(parts) > 3: level_arg = parts[3].strip()
    days = 30
    if days_arg and days_arg.isdigit():
        days = max(1, min(int(days_arg), 3650))
    level = DEFAULT_VIP
    if level_arg and level_arg.lower() in VIP_LEVELS:
        level = level_arg.lower()
    name = target_name or f"ID {target_id}"
    await add_vip(target_id, level, name, days, message.from_user.id, message.from_user.first_name or "—")
    info = VIP_LEVELS.get(level, VIP_LEVELS[DEFAULT_VIP])
    await message.answer(
        f"💎 <b>VIP выдан</b>\n\n👤 <b>{html.quote(str(name))}</b>\n{info['emoji']} {info['name']}\n"
        f"📅 Срок: <b>{days} дн.</b>\n👮 Выдал: {html.quote(message.from_user.first_name or '—')}\n\n"
        f"📋 Карточка: <code>/myvip</code>"
    )


@dp.message(Command("unvip", "снятьвип"))
async def cmd_unvip(message: Message):
    if message.chat.type == "channel":
        return
    if not await can_vip(message.from_user):
        await message.answer("❌ Только уровень 4+.")
        return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None:
        return
    if await remove_vip(target_id):
        await message.answer(f"✅ VIP снят с {html.quote(str(target_name))}.")
    else:
        await message.answer(f"❌ У {html.quote(str(target_name))} нет VIP.")


@dp.message(Command("myvip", "мойвип"))
async def cmd_myvip(message: Message):
    if message.chat.type == "channel":
        return
    vip = await get_vip(message.from_user.id)
    if not vip:
        await message.answer(
            f"💎 <b>У тебя нет VIP-статуса</b>\n\nVIP выдаётся администрацией.\n"
            f"🎁 Или автоматически за <b>{AUTO_VIP_MESSAGES}</b> сообщений!"
        )
        return
    card = await format_vip_card(
        message.from_user.id,
        username=message.from_user.username or "",
        first_name=message.from_user.first_name or "",
    )
    await message.answer(card)


@dp.message(Command("viplist", "списоквип", "випы"))
async def cmd_viplist(message: Message):
    if message.chat.type == "channel":
        return
    vips = await db.all_vip()
    if not vips:
        await message.answer("💎 <b>VIP-пользователей пока нет.</b>")
        return
    text = "💎 <b>VIP-пользователи Yami Support</b>\n\n"
    active = 0
    for vip in sorted(vips, key=lambda x: x.get("expires", 0)):
        info = get_vip_level_info(vip)
        if not info:
            continue
        active += 1
        name = vip.get("name", f"ID {vip['user_id']}")
        expires = vip.get("expires", 0)
        left_str = f"⏳ {max(0, int((expires - time.time()) / 86400))} дн." if expires else "♾ Навсегда"
        text += f"{info['emoji']} <b>{html.quote(name)}</b> — {left_str}\n"
    if active == 0:
        await message.answer("💎 <b>Активных VIP нет.</b>")
        return
    text += f"\n👥 Всего VIP: <b>{active}</b>"
    await message.answer(text)


@dp.message(Command("viptop", "виптоп"))
async def cmd_viptop(message: Message):
    if message.chat.type == "channel":
        return
    top = await top_by_period("all", limit=10, vip_only=True)
    if not top:
        await message.answer("💎 <b>VIP-пользователей пока нет.</b>")
        return
    text = "🏆 <b>VIP-ТОП по сообщениям</b>\n\n"
    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
    for i, (count, name, username, uid) in enumerate(top, 1):
        medal = medals[i - 1] if i <= len(medals) else f"{i}."
        vip = await get_vip(int(uid))
        info = get_vip_level_info(vip) if vip else None
        emoji = info["emoji"] if info else "💎"
        text += f"{medal} {emoji} {html.quote(name)} — <b>{count}</b> сообщ.\n"
    await message.answer(text)


@dp.message(Command("vipnick", "випник"))
async def cmd_vipnick(message: Message):
    if message.chat.type == "channel":
        return
    if not await is_vip(message.from_user.id):
        await message.answer("❌ Только для VIP.")
        return
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("💎 <b>Значок в нике</b>\n\n• <code>/vipnick start</code>\n• <code>/vipnick end</code>\n• <code>/vipnick off</code>")
        return
    arg = parts[1].lower()
    if arg not in ("start", "end", "off"):
        await message.answer("Использование: /vipnick start | end | off")
        return
    await set_nick_emoji(message.from_user.id, arg)
    await message.answer(f"✅ Значок в нике: <b>{arg}</b>")


@dp.message(Command("mrp"))
async def cmd_mrp(message: Message):
    if message.chat.type == "channel":
        return
    if not await is_vip(message.from_user.id):
        await message.answer("❌ Только для VIP.")
        return
    mrp = await db.kv_get("mrp", {})
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        my = [(k, v) for k, v in mrp.items() if v.get("owner") == message.from_user.id]
        if not my:
            await message.answer("📭 <b>У тебя нет личных РП-команд.</b>\n\nСоздай: <code>/mrp создать название текст</code>")
            return
        text = "📋 <b>Твои РП-команды:</b>\n\n"
        for name, info in my:
            text += f"• <code>{html.quote(name)}</code> — {html.quote(info.get('text', '—'))}\n"
        await message.answer(text)
        return
    action = parts[1].lower()
    if action == "создать" and len(parts) > 2:
        rest = parts[2].split(maxsplit=1)
        if len(rest) < 2:
            await message.answer("Использование: /mrp создать <название> <текст>")
            return
        name = rest[0].lower()[:20]
        txt = rest[1][:100]
        mrp[name] = {"owner": message.from_user.id, "text": txt}
        await db.kv_set("mrp", mrp)
        await message.answer(f"✅ РП-команда <code>{html.quote(name)}</code> создана.")
        return
    if action == "удалить" and len(parts) > 2:
        name = parts[2].strip().lower()
        if name in mrp and mrp[name]["owner"] == message.from_user.id:
            mrp.pop(name)
            await db.kv_set("mrp", mrp)
            await message.answer(f"✅ РП-команда <code>{html.quote(name)}</code> удалена.")
        else:
            await message.answer("❌ Такой РП-команды нет.")
        return
    await message.answer("📖 <b>МРП-команды</b>\n\n• <code>/mrp</code> — список\n• <code>/mrp создать название текст</code>\n• <code>/mrp удалить название</code>")


@dp.message(Command("title", "титул"))
async def cmd_title(message: Message):
    if message.chat.type == "channel":
        return
    if not await is_vip(message.from_user.id):
        await message.answer("❌ Только для VIP.")
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("📛 Использование: /title Твой титул")
        return
    title = parts[1].strip()[:32]
    extra = await db.kv_get(f"vip_extra:{message.from_user.id}", {})
    extra["title"] = title
    await db.kv_set(f"vip_extra:{message.from_user.id}", extra)
    await message.answer(f"✅ Титул установлен: <b>{html.quote(title)}</b>")


@dp.message(Command("viroll", "випроул"))
async def cmd_viroll(message: Message):
    if message.chat.type == "channel":
        return
    if not await is_mod(message.from_user):
        await message.answer("❌ Только для модераторов.")
        return
    vips = await db.all_vip()
    active = [(v["user_id"], v) for v in vips if not v.get("expires") or v["expires"] > time.time()]
    if not active:
        await message.answer("💎 Нет активных VIP.")
        return
    winner_uid, winner = random.choice(active)
    name = winner.get("name", f"ID {winner_uid}")
    info = get_vip_level_info(winner)
    await message.answer(
        f"🎲 <b>VIP-Розыгрыш!</b>\n\n🎉 Победитель: <b>{html.quote(name)}</b>\n"
        f"{info['emoji']} {info['name']}\n\n✨ Поздравляем!"
    )


@dp.message(Command("вопросы", "вопрос"))
async def cmd_questions(message: Message):
    if message.chat.type == "channel":
        return
    questions = await db.kv_get("questions", [])
    if not questions:
        await message.answer("📭 <b>Вопросов пока нет.</b>\n\nЗадай вопрос в личке боту: @YamiSupportBot")
        return
    text = "📋 <b>Последние вопросы:</b>\n\n"
    for q in questions[-10:]:
        username = f"@{html.quote(q['username'])}" if q.get("username") else "без @"
        vip_mark = " 💎" if await is_vip(q.get("id", 0)) else ""
        text += f"👤 <b>{html.quote(q['name'])}</b>{vip_mark} ({username})\n💬 {html.quote(q['text'])}\n\n"
    await message.answer(text)


async def handle_suggestion(message: Message, text: str):
    suggestions = await db.kv_get("suggestions", [])
    suggestions.append({
        "id": message.from_user.id, "name": message.from_user.first_name,
        "username": message.from_user.username, "text": text,
    })
    await db.kv_set("suggestions", suggestions[-500:])
    vip_mark = " 💎 VIP" if await is_vip(message.from_user.id) else ""
    try:
        await bot.send_message(
            MAIN_ADMIN,
            f"💡 <b>Предложение</b>{vip_mark}\n\n👤 {html.quote(message.from_user.first_name)} (@{html.quote(message.from_user.username or '')})\n\n{html.quote(text)}",
            reply_markup=reply_kb(message.from_user.id),
        )
    except Exception:
        pass
    await message.answer("✅ <b>Спасибо!</b>\n\nПредложение отправлено администрации.")


@dp.message(Command("предложение", "идея"))
async def cmd_suggestion(message: Message):
    if message.chat.type == "channel":
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        pending_suggestion.add(message.from_user.id)
        await message.answer("💡 <b>Отправь своё предложение</b>\n\nНапиши его следующим сообщением:")
        return
    await handle_suggestion(message, parts[1].strip())


@dp.message(Command("предложения", "идеи"))
async def cmd_suggestions(message: Message):
    if message.chat.type == "channel":
        return
    suggestions = await db.kv_get("suggestions", [])
    if not suggestions:
        await message.answer("📭 <b>Предложений пока нет.</b>")
        return
    text = "💡 <b>Последние предложения:</b>\n\n"
    for s in suggestions[-10:]:
        username = f"@{html.quote(s['username'])}" if s.get("username") else "без @"
        vip_mark = " 💎" if await is_vip(s.get("id", 0)) else ""
        text += f"👤 <b>{html.quote(s['name'])}</b>{vip_mark} ({username})\n💬 {html.quote(s['text'])}\n\n"
    await message.answer(text)


@dp.message(Command("модераторы", "модеры", "moders"))
async def cmd_moderators(message: Message):
    if message.chat.type == "channel":
        return
    mods = await db.all_mods()
    if not mods:
        await message.answer("👮 <b>Модераторов пока нет.</b>")
        return
    text = "👮 <b>Команда модераторов</b>\n\n"
    for m in mods:
        name = m.get("name", "")
        rank = RANKS.get(m.get("level", 0), "—")
        if name:
            text += f"{rank}\n   <b>{html.quote(name)}</b> — @{html.quote(m['username'])}\n"
        else:
            text += f"{rank}\n   @{html.quote(m['username'])}\n"
    await message.answer(text)


async def assign_rank(message: Message, level: int):
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        await message.answer("⚠️ Укажи @username.")
        return
    username = parts[1].strip().lstrip("@").lower()
    name = parts[2].strip() if len(parts) > 2 else ""
    if not username or username in (
        "модератор", "хелпер", "старший", "заместитель", "moder", "helper", "star", "zam",
    ):
        await message.answer("⚠️ Укажи корректный @username.")
        return
    if level > 5:
        await message.answer("❌ Максимальный уровень — 5.")
        return
    if await get_level(message.from_user) <= level:
        await message.answer("❌ Нельзя назначить уровень выше или равный своему.")
        return
    await db.set_mod(username, level, name)
    rank = RANKS.get(level, "—")
    display = f"{html.quote(name)} (@{html.quote(username)})" if name else f"@{html.quote(username)}"
    await message.answer(f"✅ {display} — {rank} (уровень {level}).")


@dp.message(Command("addmod", "добавить"))
async def cmd_addmod(message: Message):
    if message.chat.type == "channel":
        return
    if not await can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+.")
        return
    parts = message.text.split(maxsplit=3)
    if len(parts) < 2:
        await message.answer("Использование: /addmod @username [уровень 1-5] [Имя]")
        return
    username = parts[1].strip().lstrip("@").lower()
    level = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 1
    name = parts[3].strip() if len(parts) > 3 else ""
    if not username or username in (
        "addmod", "добавить", "модератор", "хелпер", "старший", "заместитель",
    ):
        await message.answer("⚠️ Укажи корректный @username.")
        return
    if level > 5:
        await message.answer("❌ Максимальный уровень — 5.")
        return
    if await get_level(message.from_user) <= level:
        await message.answer("❌ Нельзя назначить уровень выше или равный своему.")
        return
    await db.set_mod(username, level, name)
    rank = RANKS.get(level, "—")
    display = f"{html.quote(name)} (@{html.quote(username)})" if name else f"@{html.quote(username)}"
    await message.answer(f"✅ {display} — {rank} (уровень {level}).")


@dp.message(Command("заместитель", "zam"))
async def cmd_set_zam(message: Message):
    if message.chat.type == "channel": return
    if not await can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+."); return
    if await get_level(message.from_user) <= 5:
        await message.answer("❌ Только владелец (6 ур.)."); return
    await assign_rank(message, 5)


@dp.message(Command("старший", "star"))
async def cmd_set_star(message: Message):
    if message.chat.type == "channel": return
    if not await can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+."); return
    if await get_level(message.from_user) <= 4:
        await message.answer("❌ Нельзя назначить уровень выше или равный своему."); return
    await assign_rank(message, 4)


@dp.message(Command("модератор", "moder"))
async def cmd_set_moder(message: Message):
    if message.chat.type == "channel": return
    if not await can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+."); return
    if await get_level(message.from_user) <= 3:
        await message.answer("❌ Нельзя назначить уровень выше или равный своему."); return
    await assign_rank(message, 3)


@dp.message(Command("хелпер", "helper"))
async def cmd_set_helper(message: Message):
    if message.chat.type == "channel": return
    if not await can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+."); return
    if await get_level(message.from_user) <= 2:
        await message.answer("❌ Нельзя назначить уровень выше или равный своему."); return
    await assign_rank(message, 2)


@dp.message(Command("delmod", "удалить"))
async def cmd_delmod(message: Message):
    if message.chat.type == "channel": return
    if not await can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+."); return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Использование: /delmod @username"); return
    username = parts[1].strip().lstrip("@").lower()
    info = await db.get_mod(username)
    if not info:
        await message.answer("Такого админа нет."); return
    if await get_level(message.from_user) <= int(info.get("level", 0)):
        await message.answer("❌ Нельзя удалить админа выше или равного по уровню."); return
    await db.del_mod(username)
    await message.answer(f"✅ @{html.quote(username)} удалён из админов.")


@dp.message(Command("mods", "админы"))
async def cmd_mods(message: Message):
    if message.chat.type == "channel": return
    if not await is_mod(message.from_user):
        await message.answer("❌ Только для модераторов."); return
    mods = await db.all_mods()
    if not mods:
        await message.answer("👮 Админов/модеров пока нет."); return
    text = "👮 <b>Список админов/модеров:</b>\n\n"
    for m in mods:
        name = m.get("name", "")
        rank = RANKS.get(m.get("level", 0), "—")
        text += f"• <b>{html.quote(name)}</b> (@{html.quote(m['username'])}) — {rank}\n" if name else f"• @{html.quote(m['username'])} — {rank}\n"
    await message.answer(text)


@dp.message(Command("setrules", "задатьправила"))
async def cmd_setrules(message: Message):
    if message.chat.type == "channel": return
    if not await can_edit_content(message.from_user):
        await message.answer("❌ Только уровень 5+."); return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Использование: /setrules <текст>"); return
    await db.kv_set("rules", html.quote(parts[1]))
    await message.answer("✅ Правила обновлены.")


@dp.message(Command("setwelcome", "задатьприветствие"))
async def cmd_setwelcome(message: Message):
    if message.chat.type == "channel": return
    if not await can_edit_content(message.from_user):
        await message.answer("❌ Только уровень 5+."); return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Использование: /setwelcome <текст>"); return
    await db.kv_set("welcome", html.quote(parts[1]))
    await message.answer("✅ Приветствие обновлено.")


@dp.message(Command("warn", "варн"))
async def cmd_warn(message: Message):
    if message.chat.type == "channel": return
    if not await can_mute(message.from_user):
        await message.answer("❌ Недостаточно прав."); return
    target_id, target_name, reason = await _resolve_target(message)
    if target_id is None: return
    if not reason: reason = "Не указана"
    count = await db.add_warn(target_id, reason, message.from_user.id, message.from_user.first_name or "—")
    await message.answer(
        f"⚠️ <b>Варн выдан</b>\n\n👤 {html.quote(str(target_name))}\n📝 Причина: {html.quote(reason)}\n"
        f"📌 Всего варнов: <b>{count}</b>\n⏳ Автоснятие через {WARN_AUTO_REMOVE_DAYS} дн."
    )


@dp.message(Command("unwarn", "снятьварн", "унварн"))
async def cmd_unwarn(message: Message):
    if message.chat.type == "channel": return
    if not await can_mute(message.from_user):
        await message.answer("❌ Недостаточно прав."); return
    target_id, target_name, reason = await _resolve_target(message)
    if target_id is None: return
    if not await db.remove_last_warn(target_id):
        await message.answer(f"❌ У {html.quote(str(target_name))} нет варнов."); return
    left = await db.count_warns(target_id)
    text = f"✅ <b>Варн снят</b>\n\n👤 {html.quote(str(target_name))}\n"
    if reason: text += f"📝 Причина: {html.quote(reason)}\n"
    text += f"📌 Осталось варнов: <b>{left}</b>"
    await message.answer(text)


@dp.message(Command("clearwarns", "очиститьварны"))
async def cmd_clearwarns(message: Message):
    if message.chat.type == "channel": return
    if not await can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+."); return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None: return
    if await db.count_warns(target_id) > 0:
        await db.clear_warns(target_id)
        await message.answer(f"✅ Все варны с {html.quote(str(target_name))} сняты.")
    else:
        await message.answer(f"❌ У {html.quote(str(target_name))} нет варнов.")


@dp.message(Command("warns", "варны", "варнлист", "warnlist"))
async def cmd_warns_list(message: Message):
    if message.chat.type == "channel": return
    target_id, target_name, _ = await _resolve_target(message, allow_self=True)
    if target_id is None: return
    warns = await db.get_warns(target_id)
    if not warns:
        await message.answer(f"✅ У {html.quote(str(target_name))} нет варнов."); return
    text = f"📋 <b>Варны {html.quote(str(target_name))}:</b>\n\n"
    for i, w in enumerate(warns, 1):
        t = time.strftime("%d.%m.%Y %H:%M", time.localtime(w["time"]))
        mod_name = w.get("mod_name") or f"ID {w.get('mod_id', '—')}"
        text += f"<b>{i}.</b> {t}\n   📝 {html.quote(w.get('reason') or '—')}\n   👮 Модератор: {html.quote(str(mod_name))}\n\n"
    await message.answer(text)


@dp.message(Command("mute", "мут"))
async def cmd_mute(message: Message):
    if message.chat.type == "channel": return
    if not await can_mute(message.from_user):
        await message.answer("❌ Недостаточно прав."); return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None: return
    if await mute_user(message.chat.id, target_id, MUTE_SECONDS):
        await message.answer(f"🔇 {html.quote(str(target_name))} замучен на 24 часа.")
    else:
        await message.answer("❌ Не удалось замутить.")


@dp.message(Command("unmute", "размут"))
async def cmd_unmute(message: Message):
    if message.chat.type == "channel": return
    if not await can_mute(message.from_user):
        await message.answer("❌ Недостаточно прав."); return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None: return
    if await unmute_user(message.chat.id, target_id):
        await message.answer(f"🔊 {html.quote(str(target_name))} размучен.")
    else:
        await message.answer("❌ Не удалось размутить.")


@dp.message(Command("бан", "ban"))
async def cmd_ban(message: Message):
    if message.chat.type == "channel": return
    if not await can_ban(message.from_user):
        await message.answer("❌ Недостаточно прав (нужен уровень 3+)."); return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None: return
    try:
        await bot.ban_chat_member(message.chat.id, target_id)
        await message.answer(f"🚫 {html.quote(str(target_name))} забанен.")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@dp.message(Command("разбан", "unban"))
async def cmd_unban(message: Message):
    if message.chat.type == "channel": return
    if not await can_ban(message.from_user):
        await message.answer("❌ Недостаточно прав (нужен уровень 3+)."); return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None: return
    try:
        await bot.unban_chat_member(message.chat.id, target_id)
        await message.answer(f"✅ {html.quote(str(target_name))} разбанен.")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@dp.message(Command("кик", "kick"))
async def cmd_kick(message: Message):
    if message.chat.type == "channel": return
    if not await can_ban(message.from_user):
        await message.answer("❌ Недостаточно прав (нужен уровень 3+)."); return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None: return
    try:
        await bot.ban_chat_member(message.chat.id, target_id)
        await bot.unban_chat_member(message.chat.id, target_id)
        await message.answer(f"👢 {html.quote(str(target_name))} кикнут.")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@dp.message(Command("автомуть", "automute"))
async def cmd_automute(message: Message):
    if message.chat.type == "channel": return
    global AUTO_MUTE_18
    if not await is_mod(message.from_user):
        await message.answer("❌ Только для модераторов."); return
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer(f"🔧 <b>Автомуть 18+:</b> {'🟢 ВКЛ' if AUTO_MUTE_18 else '🔴 ВЫКЛ'}\nИспользование: /автомуть вкл / выкл")
        return
    arg = parts[1].lower()
    if arg in ("вкл", "on", "1", "true"):
        AUTO_MUTE_18 = True; await message.answer("✅ Автомуть 18+ включён.")
    elif arg in ("выкл", "off", "0", "false"):
        AUTO_MUTE_18 = False; await message.answer("🛑 Автомуть 18+ выключен.")
    else:
        await message.answer("Использование: /автомуть вкл / выкл")


@dp.message(Command("антиспам", "antispam"))
async def cmd_antispam(message: Message):
    if message.chat.type == "channel": return
    global ANTISPAM_ENABLED
    if not await is_mod(message.from_user):
        await message.answer("❌ Только для модераторов."); return
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer(f"🛡 <b>Антиспам:</b> {'🟢 ВКЛ' if ANTISPAM_ENABLED else '🔴 ВЫКЛ'}\nИспользование: /антиспам вкл / выкл")
        return
    arg = parts[1].lower()
    if arg in ("вкл", "on", "1", "true"):
        ANTISPAM_ENABLED = True; await db.kv_set("antispam", True); await message.answer("✅ Антиспам включён.")
    elif arg in ("выкл", "off", "0", "false"):
        ANTISPAM_ENABLED = False; await db.kv_set("antispam", False); await message.answer("🛑 Антиспам выключен.")
    else:
        await message.answer("Использование: /антиспам вкл / выкл")


@dp.message(Command("топ", "top"))
async def cmd_top(message: Message):
    if message.chat.type == "channel": return
    parts = message.text.split()
    period = parts[1].lower() if len(parts) > 1 else "all"
    if period in ("день", "day"): label, key = "за день", "day"
    elif period in ("неделя", "week"): label, key = "за неделю", "week"
    elif period in ("месяц", "month"): label, key = "за месяц", "month"
    else: label, key = "за всё время", "all"
    top = await top_by_period(key)
    if not top:
        await message.answer(f"📊 Пока нет данных для топа {label}."); return
    text = f"🏆 <b>Топ по сообщениям {label}:</b>\n\n"
    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
    for i, (count, name, username, uid) in enumerate(top, 1):
        medal = medals[i - 1] if i <= len(medals) else f"{i}."
        vip_mark = " 💎" if await is_vip(int(uid)) else ""
        text += f"{medal} {html.quote(name)}{vip_mark} — <b>{count}</b> сообщ.\n"
    await message.answer(text)


@dp.message(Command("versions", "версии"))
async def cmd_versions(message: Message):
    if message.chat.type == "channel": return
    await message.answer("📱 <b>Выбери версию PUBG (APK и OBB):</b>", reply_markup=versions_menu())


@dp.message(Command("video", "видео"))
async def cmd_video(message: Message):
    if message.chat.type == "channel": return
    await message.answer("🎬 <b>Видео-инструкции:</b>\nВыбери, что посмотреть 👇", reply_markup=video_menu())


@dp.message(Command("contacts", "контакты"))
async def cmd_contacts(message: Message):
    if message.chat.type == "channel": return
    await message.answer(
        f"📞 <b>Контакты</b>\n\n👑 Владелец: @yami_owner\n🛡️ Менеджер: @TTBUBLIKI\n💬 Чат: {CHAT}\n📢 Канал: {CHANNEL}",
        reply_markup=main_menu(),
    )


@dp.message(Command("faq", "частые"))
async def cmd_faq(message: Message):
    if message.chat.type == "channel": return
    await message.answer("❓ <b>Частые вопросы</b>\n\n• как установить\n• где скачать\n• не работает\n• приватный софт\n• туториалы\n• реклама\n• бан")


@dp.message(Command("rules", "правила"))
async def cmd_rules(message: Message):
    if message.chat.type == "channel": return
    rules = await db.kv_get("rules") or DEFAULT_RULES
    await message.answer(rules)


@dp.message(Command("info", "инфо"))
async def cmd_info(message: Message):
    if message.chat.type == "channel": return
    await message.answer(
        f"🤖 <b>О боте</b>\n\nЯ — <b>Yami Support</b>, официальный помощник канала <b>PUBG APK OBB</b>.\nПомогаю найти APK и OBB для разных регионов PUBG.\n\n📢 Канал: {CHANNEL}",
        reply_markup=main_menu(),
    )


@dp.message(Command("ping", "пинг"))
async def cmd_ping(message: Message):
    if message.chat.type == "channel": return
    await message.answer("🏓 <b>Pong!</b> Бот работает.")


# ================= CALLBACKS =================
@dp.callback_query(F.data.startswith("reply_"))
async def cb_reply(callback: CallbackQuery):
    if not await is_mod(callback.from_user):
        await callback.answer("Только для администраторов.", show_alert=True); return
    user_id = int(callback.data.split("_", 1)[1])
    pending_reply[callback.from_user.id] = (user_id, time.time())
    await callback.message.answer(f"✍️ Напиши ответ для пользователя <code>{user_id}</code> (следующим сообщением):")
    await callback.answer()


@dp.callback_query(F.data == "suggest")
async def cb_suggest(callback: CallbackQuery):
    pending_suggestion.add(callback.from_user.id)
    await callback.message.answer("💡 <b>Предложение</b>\n\nНапиши своё предложение следующим сообщением:")
    await callback.answer()


@dp.callback_query(F.data == "settings")
async def cb_settings(callback: CallbackQuery):
    if not await is_mod(callback.from_user):
        await callback.answer("Только для модераторов.", show_alert=True); return
    await callback.message.edit_reply_markup(reply_markup=settings_menu())
    await callback.answer()


@dp.callback_query(F.data == "vip_menu")
async def cb_vip_menu(callback: CallbackQuery):
    await callback.message.edit_reply_markup(reply_markup=vip_menu())
    await callback.answer()


@dp.callback_query(F.data == "vip_my")
async def cb_vip_my(callback: CallbackQuery):
    await callback.answer()
    vip = await get_vip(callback.from_user.id)
    if not vip:
        await callback.message.answer("💎 <b>У тебя нет VIP-статуса</b>\n\nVIP выдаётся администрацией за активность.")
        return
    card = await format_vip_card(
        callback.from_user.id,
        username=callback.from_user.username or "",
        first_name=callback.from_user.first_name or "",
    )
    await callback.message.answer(card)


@dp.callback_query(F.data == "vip_list")
async def cb_vip_list(callback: CallbackQuery):
    await callback.answer(); await cmd_viplist(callback.message)


@dp.callback_query(F.data == "vip_top")
async def cb_vip_top(callback: CallbackQuery):
    await callback.answer(); await cmd_viptop(callback.message)


@dp.callback_query(F.data == "vip_info")
async def cb_vip_info(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer(
        f"💎 <b>О VIP-статусе</b>\n\nVIP выдаётся администрацией за активность и поддержку чата.\n\n"
        f"📌 <b>Что даёт VIP:</b>\n• Карточка /myvip\n• VIP-бейдж 💎 в чате\n• Освобождение от фильтров\n"
        f"• VIP-топ /viptop\n• Титул /title\n• РП-команды /mrp\n• Значок в нике /vipnick\n• Приоритет в вопросах\n\n"
        f"🎁 <b>Авто-VIP:</b> за {AUTO_VIP_MESSAGES} сообщений\n→ VIP {VIP_LEVELS[AUTO_VIP_LEVEL]['name']} на {AUTO_VIP_DAYS} дн.\n\n"
        f"👮 Выдают: уровень 4+"
    )


@dp.callback_query(F.data == "toggle_antispam")
async def cb_toggle_antispam(callback: CallbackQuery):
    global ANTISPAM_ENABLED
    if not await is_mod(callback.from_user):
        await callback.answer("Только для модераторов.", show_alert=True); return
    ANTISPAM_ENABLED = not ANTISPAM_ENABLED
    await db.kv_set("antispam", ANTISPAM_ENABLED)
    await callback.message.edit_reply_markup(reply_markup=settings_menu())
    await callback.answer(f"Антиспам: {'ВКЛ' if ANTISPAM_ENABLED else 'ВЫКЛ'}")


@dp.callback_query(F.data == "toggle_link")
async def cb_toggle_link(callback: CallbackQuery):
    global LINK_FILTER_ENABLED
    if not await is_mod(callback.from_user):
        await callback.answer("Только для модераторов.", show_alert=True); return
    LINK_FILTER_ENABLED = not LINK_FILTER_ENABLED
    await db.kv_set("link_filter", LINK_FILTER_ENABLED)
    await callback.message.edit_reply_markup(reply_markup=settings_menu())
    await callback.answer(f"Фильтр ссылок: {'ВКЛ' if LINK_FILTER_ENABLED else 'ВЫКЛ'}")


@dp.callback_query(F.data == "back_menu")
async def cb_back_menu(callback: CallbackQuery):
    await callback.message.edit_reply_markup(reply_markup=main_menu()); await callback.answer()


@dp.callback_query(F.data == "versions_menu")
async def cb_versions_menu(callback: CallbackQuery):
    await callback.message.edit_reply_markup(reply_markup=versions_menu()); await callback.answer()


@dp.callback_query(F.data == "kr_obb")
async def cb_kr_obb(callback: CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📥 KR 32 OBB", url=FILES["KR"]["32 OBB"]),
         InlineKeyboardButton(text="📥 KR 64 OBB", url=FILES["KR"]["64 OBB"])],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="versions_menu")],
    ])
    await callback.message.edit_reply_markup(reply_markup=kb); await callback.answer()


# ================= ВХОД В ЧАТ =================
@dp.chat_member()
async def on_new_member(event: ChatMemberUpdated):
    if event.chat.type == "channel": return
    if event.new_chat_member.status == ChatMemberStatus.MEMBER:
        user = event.new_chat_member.user
        welcome = await db.kv_get("welcome") or DEFAULT_WELCOME
        rules = await db.kv_get("rules") or DEFAULT_RULES
        welcome = welcome.replace("{name}", html.quote(user.first_name))
        try:
            await event.bot.send_message(event.chat.id, welcome + "\n\n" + rules, parse_mode="HTML")
        except Exception as e:
            logger.warning("welcome error: %s", e)


# ================= ОБРАБОТКА ТЕКСТА =================
@dp.message(F.text)
async def handle_text(message: Message):
    if message.from_user and message.from_user.is_bot: return
    if message.chat.type == "channel": return
    if message.text.lower().startswith(("/start", "/help", "/помощь")): return
    if message.text.startswith("/"): return

    user_id = message.from_user.id
    if message.chat.type != "private" and message.from_user.username:
        USER_CACHE[message.from_user.username.lower()] = message.from_user.id

    if message.chat.type == "private":
        not_subbed = await check_subscriptions(user_id)
        if not_subbed:
            await message.answer("🔒 <b>Для доступа нужно подписаться на каналы:</b>", reply_markup=sub_keyboard(not_subbed))
            return

    if message.chat.type != "private":
        if await handle_spam(message): return

    if (message.chat.type != "private" and LINK_FILTER_ENABLED
            and not await is_mod(message.from_user) and not await is_vip(user_id)):
        text_to_check = (message.text or "") + " " + (message.caption or "")
        if has_link(text_to_check):
            try: await message.delete()
            except Exception: pass
            ok = await mute_user(message.chat.id, user_id, LINK_MUTE_SECONDS)
            if ok:
                await message.answer(f"🚫 {html.quote(message.from_user.first_name)} замучен на 24 часа за ссылку.\nСообщение удалено.")
            else:
                await message.answer(f"⚠️ {html.quote(message.from_user.first_name)}, ссылки запрещены!")
            return

    if (message.chat.type != "private"
            and not await is_mod(message.from_user) and not await is_vip(user_id)):
        if is_caps(message.text or ""):
            try: await message.delete()
            except Exception: pass
            await message.answer(f"⚠️ {html.quote(message.from_user.first_name)}, не пиши КАПСОМ!"); return

    if (message.chat.type != "private" and AUTO_MUTE_18
            and not await is_mod(message.from_user) and not await is_vip(user_id)):
        caption = (message.caption or "").lower()
        if message.animation or message.video or message.photo or message.sticker:
            if is_bad_content(caption):
                if await mute_user(message.chat.id, user_id, MUTE_SECONDS):
                    await message.answer(f"🚫 {html.quote(message.from_user.first_name)} замучен на 24 часа за 18+ контент.")
                return
        if is_bad_content(message.text or ""):
            if await mute_user(message.chat.id, user_id, MUTE_SECONDS):
                await message.answer(f"🚫 {html.quote(message.from_user.first_name)} замучен на 24 часа за 18+ контент.")
            return

    if user_id in pending_suggestion:
        pending_suggestion.discard(user_id)
        await handle_suggestion(message, message.text)
        return

    if user_id in pending_reply:
        target_id, ts = pending_reply[user_id]
        if time.time() - ts > REPLY_TIMEOUT:
            pending_reply.pop(user_id, None)
        elif await is_mod(message.from_user):
            pending_reply.pop(user_id, None)
            try:
                await bot.send_message(target_id, f"💬 <b>Ответ администрации:</b>\n\n{html.quote(message.text)}")
                await message.answer(f"✅ Ответ отправлен пользователю <code>{target_id}</code>.")
            except Exception as e:
                await message.answer(f"❌ Не удалось отправить: {e}")
            return

    if message.chat.type != "private":
        new_ach = await record_message(message.from_user)
        await check_auto_vip(message.from_user, message.chat.id)
        if new_ach:
            for code in new_ach:
                info = ACHIEVEMENT_LIST.get(code)
                if info:
                    try:
                        await message.answer(f"🎉 <b>Новое достижение!</b>\n\n{info['emoji']} <b>{info['name']}</b>\n📝 {info['desc']}")
                    except Exception:
                        pass
        if not (message.text.startswith("!") or message.reply_to_message):
            return

    now = time.time()
    if user_id in last_msg and now - last_msg[user_id] < COOLDOWN: return
    last_msg[user_id] = now
    text = (message.text or "").lower()

    if message.chat.type != "private" and await is_vip(user_id) and text:
        first_word = text.split()[0].lstrip("/!") if text else ""
        mrp = await db.kv_get("mrp", {})
        if first_word in mrp and mrp[first_word]["owner"] == user_id:
            await message.answer(f"🔹 <b>{html.quote(first_word)}</b>\n{html.quote(mrp[first_word]['text'])}")
            return

    if text.startswith("!видео") or text.startswith("!video"):
        await cmd_video(message); return

    for alias, region in ALIASES.items():
        if text.startswith(alias):
            await message.answer(f"📦 <b>{region}</b> — выбери файл:", reply_markup=region_menu(region))
            return

    if "как установить" in text or "установка" in text or "установить софт" in text:
        await message.answer(FAQ["как установить"], disable_web_page_preview=True); return

    for key, answer in FAQ.items():
        if key in text:
            await message.answer(answer, disable_web_page_preview=True); return

    if message.chat.type == "private":
        questions = await db.kv_get("questions", [])
        questions.append({
            "id": user_id, "name": message.from_user.first_name,
            "username": message.from_user.username, "text": message.text,
        })
        await db.kv_set("questions", questions[-500:])
        vip_mark = " 💎 VIP" if await is_vip(user_id) else ""
        question = (
            f"❓ <b>Вопрос от пользователя</b>{vip_mark}\n\n"
            f"👤 {html.quote(message.from_user.first_name)} (@{html.quote(message.from_user.username or '')})\n\n"
            f"{html.quote(message.text)}"
        )
        sent = False
        try:
            await bot.send_message(MAIN_ADMIN, question, reply_markup=reply_kb(user_id))
            sent = True
        except Exception:
            pass
        if sent:
            await message.answer("📨 <b>Вопрос отправлен!</b>\n\nАдминистрация скоро ответит.")
        else:
            await message.answer(
                "🤔 Не понял вопрос. Попробуй:\n• <code>!гл</code>, <code>!вн</code>, <code>!кр</code>\n• /versions\n• /help"
            )


# ================= ЗАПУСК =================
async def main():
    await db.connect()
    global ANTISPAM_ENABLED, LINK_FILTER_ENABLED
    antispam = await db.kv_get("antispam")
    if antispam is not None: ANTISPAM_ENABLED = bool(antispam)
    lf = await db.kv_get("link_filter")
    if lf is not None: LINK_FILTER_ENABLED = bool(lf)

    await bot.delete_webhook(drop_pending_updates=True)
    me = await bot.get_me()
    logger.info("Бот запущен: @%s", me.username)

    asyncio.create_task(auto_remove_warns_task())
    asyncio.create_task(auto_remove_vip_task())
    asyncio.create_task(cleanup_pending_reply_task())

    try:
        await dp.start_polling(
            bot,
            allowed_updates=["message", "callback_query", "chat_member", "chat_join_request"],
        )
    finally:
        await db.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен")
