# bot.py — Yami Support Bot (Railway-ready: healthcheck + SQLite + aiogram 3)
import asyncio
import json
import logging
import os
import random
import re
import time

import aiosqlite
from aiohttp import web
from aiogram import Bot, Dispatcher, F, html
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ChatMemberStatus, ParseMode
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    ChatMemberUpdated,
    ChatPermissions,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from dotenv import load_dotenv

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
    raise SystemExit("❌ BOT_TOKEN не задан в .env или Variables")

PORT = int(os.getenv("PORT", "8080"))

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

RANKS = {6: "👑 Владыка YAMI", 5: "💎 Заместитель", 4: "🔥 Старший модератор", 3: "⚡ Модератор", 2: "🌟 Помощник", 1: "🍀 Наблюдатель"}
VIP_LEVELS = {"bronze": {"name": "🥉 Бронза", "emoji": "🥉"}, "silver": {"name": "🥈 Серебро", "emoji": "🥈"}, "gold": {"name": "🥇 Золото", "emoji": "🥇"}, "diamond": {"name": "💎 Алмаз", "emoji": "💎"}, "legend": {"name": "👑 Легенда", "emoji": "👑"}}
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
LINK_REGEX = re.compile(r"(https?://\S+|www\.\S+|t\.me/\S+|telegram\.me/\S+|\b\w+\.(com|ru|net|org|io|me|gg|xyz|tk|info|site|online|club|app|dev)\b)", re.IGNORECASE)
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
    "KR": {"32 APK": "https://t.me/pubgmobileapkobbofficial/32", "64 APK": "https://t.me/pubgmobileapkobbofficial/30", "32 OBB": "https://t.me/pubgmobileapkobbofficial/33", "64 OBB": "https://t.me/pubgmobileapkobbofficial/31"},
    "LIGHT": {"32 APK": "https://t.me/pubgmobileapkobbofficial/34", "64 APK": "https://t.me/pubgmobileapkobbofficial/35"},
    "TW": {"32 APK": "https://t.me/pubgmobileapkobbofficial/37", "64 APK": "https://t.me/pubgmobileapkobbofficial/36"},
}
VIDEOS = {"установка": TUTORIALS, "туториал": TUTORIALS, "обзор": CHANNEL}
ALIASES = {"!гл": "GL", "!gl": "GL", "!глобал": "GL", "!вн": "VN", "!vn": "VN", "!вьетнам": "VN", "!кр": "KR", "!kr": "KR", "!корея": "KR", "!лайт": "LIGHT", "!light": "LIGHT", "!тв": "TW", "!tw": "TW", "!тайвань": "TW"}

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

DEFAULT_RULES = "📜 <b>Правила чата:</b>\n\n1️⃣ Без спама и рекламы\n2️⃣ Без оскорблений\n3️⃣ Вопросы — по теме\n4️⃣ Ссылки запрещены (мут 24ч)"
DEFAULT_WELCOME = "👋 <b>Привет, {name}!</b>\n\nДобро пожаловать в <b>Chatik YAMI</b> 🎮\n\n📌 Навигация — в закреплённом сообщении.\n❓ Вопросы — в личке боту @YamiSupportBot."

last_msg = {}
COOLDOWN = 2
pending_reply = {}
REPLY_TIMEOUT = 600
pending_suggestion = set()
USER_CACHE = {}
SPAM_TRACK = {}

# ================= SQLITE =================
DB_PATH = "/tmp/yami.db"
SCHEMA = """
CREATE TABLE IF NOT EXISTS stats (user_id INTEGER PRIMARY KEY, name TEXT DEFAULT '', username TEXT DEFAULT '', messages TEXT DEFAULT '[]');
CREATE TABLE IF NOT EXISTS warns (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, reason TEXT, time REAL, mod_id INTEGER, mod_name TEXT);
CREATE TABLE IF NOT EXISTS vip (user_id INTEGER PRIMARY KEY, level TEXT, name TEXT, since REAL, expires REAL, mod_id INTEGER, mod_name TEXT);
CREATE TABLE IF NOT EXISTS xp (user_id INTEGER PRIMARY KEY, xp INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS achievements (user_id INTEGER, code TEXT, PRIMARY KEY (user_id, code));
CREATE TABLE IF NOT EXISTS badges (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, badge TEXT, time REAL, mod_id INTEGER, mod_name TEXT, UNIQUE(user_id, badge));
CREATE TABLE IF NOT EXISTS mods (username TEXT PRIMARY KEY, level INTEGER, name TEXT);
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
        async with self._conn.execute("SELECT messages FROM stats WHERE user_id=?", (user_id,)) as cur:
            row = await cur.fetchone()
        msgs = json.loads(row["messages"]) if row else []
        msgs.append(now)
        if len(msgs) > 5000: msgs = msgs[-5000:]
        await self._conn.execute("""INSERT INTO stats(user_id, name, username, messages) VALUES(?,?,?,?)
            ON CONFLICT(user_id) DO UPDATE SET name=excluded.name, username=excluded.username, messages=excluded.messages""",
            (user_id, name, username, json.dumps(msgs)))
        await self._conn.commit()

    async def get_messages(self, user_id):
        async with self._conn.execute("SELECT messages FROM stats WHERE user_id=?", (user_id,)) as cur:
            row = await cur.fetchone()
        return json.loads(row["messages"]) if row else []

    async def all_stats(self):
        async with self._conn.execute("SELECT * FROM stats") as cur:
            return [dict(r) for r in await cur.fetchall()]

    async def add_warn(self, user_id, reason, mod_id, mod_name):
        await self._conn.execute("INSERT INTO warns(user_id, reason, time, mod_id, mod_name) VALUES(?,?,?,?,?)",
            (user_id, reason, time.time(), mod_id, mod_name))
        await self._conn.commit()
        return await self.count_warns(user_id)

    async def count_warns(self, user_id):
        async with self._conn.execute("SELECT COUNT(*) c FROM warns WHERE user_id=?", (user_id,)) as cur:
            return (await cur.fetchone())["c"]

    async def get_warns(self, user_id):
        async with self._conn.execute("SELECT * FROM warns WHERE user_id=? ORDER BY time", (user_id,)) as cur:
            return [dict(r) for r in await cur.fetchall()]

    async def remove_last_warn(self, user_id):
        async with self._conn.execute("SELECT id FROM warns WHERE user_id=? ORDER BY time DESC LIMIT 1", (user_id,)) as cur:
            row = await cur.fetchone()
        if not row: return False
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
        await self._conn.execute("""INSERT INTO vip(user_id, level, name, since, expires, mod_id, mod_name) VALUES(?,?,?,?,?,?,?)
            ON CONFLICT(user_id) DO UPDATE SET level=excluded.level, name=excluded.name, since=excluded.since, expires=excluded.expires, mod_id=excluded.mod_id, mod_name=excluded.mod_name""",
            (user_id, level, name, now, now + days * 86400, mod_id, mod_name))
        await self._conn.commit()

    async def get_vip(self, user_id):
        async with self._conn.execute("SELECT * FROM vip WHERE user_id=?", (user_id,)) as cur:
            row = await cur.fetchone()
        if not row: return None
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
        await self._conn.execute("DELETE FROM vip WHERE expires > 0 AND expires < ?", (time.time(),))
        await self._conn.commit()

    async def get_xp(self, user_id):
        async with self._conn.execute("SELECT xp FROM xp WHERE user_id=?", (user_id,)) as cur:
            row = await cur.fetchone()
        return row["xp"] if row else 0

    async def add_xp(self, user_id, amount):
        await self._conn.execute("""INSERT INTO xp(user_id, xp) VALUES(?,?)
            ON CONFLICT(user_id) DO UPDATE SET xp = xp + ?""", (user_id, amount, amount))
        await self._conn.commit()
        return await self.get_xp(user_id)

    async def get_achievements(self, user_id):
        async with self._conn.execute("SELECT code FROM achievements WHERE user_id=?", (user_id,)) as cur:
            return [r["code"] for r in await cur.fetchall()]

    async def add_achievement(self, user_id, code):
        await self._conn.execute("INSERT OR IGNORE INTO achievements(user_id, code) VALUES(?,?)", (user_id, code))
        await self._conn.commit()

    async def add_badge(self, user_id, badge, mod_id, mod_name):
        try:
            await self._conn.execute("INSERT INTO badges(user_id, badge, time, mod_id, mod_name) VALUES(?,?,?,?,?)",
                (user_id, badge, time.time(), mod_id, mod_name))
            await self._conn.commit()
            return True
        except aiosqlite.IntegrityError:
            return False

    async def remove_badge(self, user_id, badge):
        cur = await self._conn.execute("DELETE FROM badges WHERE user_id=? AND badge=?", (user_id, badge))
        await self._conn.commit()
        return cur.rowcount > 0

    async def get_badges(self, user_id):
        async with self._conn.execute("SELECT * FROM badges WHERE user_id=? ORDER BY time", (user_id,)) as cur:
            return [dict(r) for r in await cur.fetchall()]

    async def get_mod(self, username):
        async with self._conn.execute("SELECT * FROM mods WHERE username=?", (username.lower(),)) as cur:
            row = await cur.fetchone()
        return dict(row) if row else None

    async def set_mod(self, username, level, name):
        await self._conn.execute("""INSERT INTO mods(username, level, name) VALUES(?,?,?)
            ON CONFLICT(username) DO UPDATE SET level=excluded.level, name=excluded.name""", (username.lower(), level, name))
        await self._conn.commit()

    async def del_mod(self, username):
        await self._conn.execute("DELETE FROM mods WHERE username=?", (username.lower(),))
        await self._conn.commit()

    async def all_mods(self):
        async with self._conn.execute("SELECT * FROM mods ORDER BY level DESC") as cur:
            return [dict(r) for r in await cur.fetchall()]

    async def kv_get(self, key, default=None):
        async with self._conn.execute("SELECT value FROM kv WHERE key=?", (key,)) as cur:
            row = await cur.fetchone()
        return json.loads(row["value"]) if row else default

    async def kv_set(self, key, value):
        await self._conn.execute("""INSERT INTO kv(key, value) VALUES(?,?)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value""", (key, json.dumps(value, ensure_ascii=False)))
        await self._conn.commit()

    async def auto_vip_given(self, user_id):
        async with self._conn.execute("SELECT 1 FROM auto_vip_given WHERE user_id=?", (user_id,)) as cur:
            return (await cur.fetchone()) is not None

    async def mark_auto_vip(self, user_id):
        await self._conn.execute("INSERT OR IGNORE INTO auto_vip_given(user_id) VALUES(?)", (user_id,))
        await self._conn.commit()

db = DB()

# ================= ХЕЛПЕРЫ ПРАВ =================
async def get_mod_info(username):
    return await db.get_mod(username.lower()) if username else None

async def get_level(user):
    if user.id == MAIN_ADMIN: return 6
    if getattr(user, "username", None):
        info = await get_mod_info(user.username)
        if info: return int(info.get("level", 0))
    return 0

async def is_mod(user): return await get_level(user) >= 1
async def can_add_mods(user): return await get_level(user) >= 4
async def can_edit_content(user): return await get_level(user) >= 5
async def can_mute(user): return await get_level(user) >= 2
async def can_ban(user): return await get_level(user) >= 3
async def can_vip(user): return await get_level(user) >= 4

def is_bad_content(text):
    return bool(text) and any(w in text.lower() for w in BAD_WORDS)

def has_link(text):
    return bool(text) and bool(LINK_REGEX.search(text))

def is_caps(text):
    if not text or len(text) < 12: return False
    words = text.split()
    letters = [c for c in text if c.isalpha()]
    if len(letters) < 8: return False
    long_letters = [c for w in words if len([x for x in w if x.isalpha()]) >= 5 for c in w if c.isalpha()]
    if len(long_letters) < 6: return False
    return sum(1 for c in long_letters if c.isupper()) / len(long_letters) > 0.7

async def find_id_by_username(username):
    uname = username.lower().lstrip("@")
    if uname in USER_CACHE: return USER_CACHE[uname]
    for row in await db.all_stats():
        if (row.get("username") or "").lower() == uname:
            USER_CACHE[uname] = row["user_id"]
            return row["user_id"]
    return None

# ================= FORCE SUB =================
async def check_subscriptions(user_id):
    if user_id == MAIN_ADMIN: return []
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
    kb = [[InlineKeyboardButton(text=f"📢 Подписаться на канал #{i}", url=url)] for i, (_, url) in enumerate(not_subbed, 1)]
    kb.append([InlineKeyboardButton(text="✅ Проверить", callback_data="check_sub")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

@dp.callback_query(F.data == "check_sub")
async def cb_check_sub(callback):
    not_subbed = await check_subscriptions(callback.from_user.id)
    if not_subbed:
        await callback.answer("❌ Ты ещё не подписан на все каналы", show_alert=True)
        await callback.message.edit_reply_markup(reply_markup=sub_keyboard(not_subbed))
        return
    await callback.answer("✅ Подписка подтверждена!")
    await callback.message.answer("🎉 <b>Добро пожаловать!</b>\n\nСсылка на приватный канал:\n" + PRIVATE_CHANNEL_LINK)

@dp.chat_join_request()
async def on_join_request(event):
    user_id = event.from_user.id
    not_subbed = await check_subscriptions(user_id)
    if not not_subbed:
        try: await bot.approve_chat_join_request(event.chat.id, user_id)
        except Exception as e: logger.warning("approve error: %s", e)
    else:
        try: await bot.send_message(user_id, "🔒 <b>Для одобрения заявки подпишись на каналы:</b>", reply_markup=sub_keyboard(not_subbed))
        except Exception as e: logger.warning("join_request notify error: %s", e)

# ================= XP / ACHIEVEMENTS / BADGES / PROFILE =================
async def get_xp(user_id): return await db.get_xp(user_id)
async def add_xp(user_id, amount): return await db.add_xp(user_id, amount)

async def get_level_progress(user_id):
    xp = await db.get_xp(user_id)
    lvl, need, total_need = 1, XP_LEVEL_BASE, 0
    while lvl < MAX_LEVEL and xp >= total_need + need:
        total_need += need; lvl += 1; need = int(need * XP_LEVEL_MULTIPLIER)
    current = xp - total_need
    pct = min(100, int(current / need * 100)) if need > 0 else 100
    return lvl, current, need, pct

async def get_level_xp(user_id): return (await get_level_progress(user_id))[0]
def format_xp_bar(pct): return "█" * (pct // 10) + "░" * (10 - pct // 10)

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

async def check_achievements(user_id):
    earned = await db.get_achievements(user_id)
    new_ones = []
    total = len(await db.get_messages(user_id))
    lvl = await get_level_xp(user_id)
    vip = await is_vip(user_id)
    warns = await db.count_warns(user_id)
    prof = await db.kv_get(f"profile:{user_id}", {})
    rep = prof.get("reputation", 0)
    async def add(code):
        if code not in earned:
            await db.add_achievement(user_id, code); new_ones.append(code)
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

async def format_achievements(user_id):
    earned = await db.get_achievements(user_id)
    text = "🏆 <b>Достижения</b>\n\n"
    for code, info in ACHIEVEMENT_LIST.items():
        if code in earned: text += f"{info['emoji']} <b>{info['name']}</b> — {info['desc']}\n"
        else: text += f"🔒 <s>{info['name']}</s> — {info['desc']}\n"
    return text + f"\n📊 Получено: <b>{len(earned)}/{len(ACHIEVEMENT_LIST)}</b>"

async def add_badge(user_id, badge, mod_id, mod_name): return await db.add_badge(user_id, badge, mod_id, mod_name)
async def remove_badge(user_id, badge): return await db.remove_badge(user_id, badge)
async def get_badges(user_id): return await db.get_badges(user_id)

async def format_badges(user_id):
    badges = await db.get_badges(user_id)
    if not badges: return "🏅 <b>Бейджи</b>\n\n📭 Пока нет бейджей."
    text = "🏅 <b>Бейджи</b>\n\n"
    for b in badges:
        t = time.strftime("%d.%m.%Y", time.localtime(b["time"]))
        text += f"🏅 <b>{html.quote(b['badge'])}</b>\n   📅 {t} • 👮 {html.quote(b['mod_name'])}\n"
    return text

async def get_profile(user_id):
    key = f"profile:{user_id}"
    prof = await db.kv_get(key)
    if not prof:
        now = time.time()
        prof = {"first_seen": now, "last_active": now, "reputation": 0, "desc": "", "username": "", "name": ""}
        await db.kv_set(key, prof)
    return prof

async def update_profile_activity(user_id, username="", name=""):
    prof = await get_profile(user_id)
    prof["last_active"] = time.time()
    if username: prof["username"] = username
    if name: prof["name"] = name
    await db.kv_set(f"profile:{user_id}", prof)

async def record_message(user):
    await db.record_message(user.id, user.first_name or "", user.username or "")
    await update_profile_activity(user.id, user.username or "", user.first_name or "")
    await db.add_xp(user.id, XP_PER_MESSAGE)
    return await check_achievements(user.id)

async def top_by_period(period, limit=10, vip_only=False):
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
        if vip_only and uid not in vip_ids: continue
        msgs = json.loads(row.get("messages") or "[]")
        count = sum(1 for t in msgs if t >= start)
        if count <= 0: continue
        username = (row.get("username") or "").lower()
        key = username if username else str(uid)
        if key in merged: merged[key]["count"] += count
        else: merged[key] = {"count": count, "name": row.get("name", ""), "username": username, "uid": uid}
    result = [(v["count"], v["name"], v["username"], v["uid"]) for v in merged.values()]
    result.sort(reverse=True)
    return result[:limit]

async def generate_activity_text(user_id, days=14):
    msgs = await db.get_messages(user_id)
    now = time.time()
    by_day = {}
    for t in msgs:
        key = time.strftime("%Y-%m-%d", time.localtime(t))
        by_day[key] = by_day.get(key, 0) + 1
    labels, values = [], []
    for i in range(days - 1, -1, -1):
        ts = now - i * 86400
        key = time.strftime("%Y-%m-%d", time.localtime(ts))
        labels.append(time.strftime("%d.%m", time.localtime(ts)))
        values.append(by_day.get(key, 0))
    max_val = max(values) if values else 1
    if max_val == 0: max_val = 1
    lines = ["📊 <b>Активность за 14 дней:</b>\n"]
    for lbl, v in zip(labels, values):
        bar_len = int(v / max_val * 10)
        lines.append(f"<code>{lbl}</code> `{'█' * bar_len}{'░' * (10 - bar_len)}` <b>{v}</b>")
    return "\n".join(lines)

# ================= VIP =================
async def get_vip(user_id): return await db.get_vip(user_id)
async def is_vip(user_id): return (await db.get_vip(user_id)) is not None

async def add_vip(user_id, level, name, days, mod_id, mod_name):
    if level not in VIP_LEVELS: level = DEFAULT_VIP
    await db.add_vip(user_id, level, name, days, mod_id, mod_name)

async def remove_vip(user_id):
    if not await is_vip(user_id): return False
    await db.remove_vip(user_id); return True

def get_vip_level_info(vip):
    return VIP_LEVELS.get(vip.get("level", DEFAULT_VIP), VIP_LEVELS[DEFAULT_VIP]) if vip else None

def format_time_left(expires):
    if not expires: return "♾ <b>Навсегда</b>"
    left = expires - time.time()
    if left <= 0: return "⌛ <b>Истёк</b>"
    days, hours, minutes = int(left // 86400), int((left % 86400) // 3600), int((left % 3600) // 60)
    parts = []
    if days > 0: parts.append(f"<b>{days}</b> дн.")
    if hours > 0: parts.append(f"<b>{hours}</b> ч.")
    if minutes > 0 and days == 0: parts.append(f"<b>{minutes}</b> мин.")
    return "⏳ " + " ".join(parts) if parts else "⏳ <b>0</b> мин."

async def format_vip_card(user_id, username="", first_name=""):
    vip = await get_vip(user_id)
    if not vip: return ""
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
    lvl = 6 if user_id == MAIN_ADMIN else int((await get_mod_info(username) or {}).get("level", 0))
    rank_line = RANKS.get(lvl, "👤 Пользователь")
    if expires and vip.get("since"):
        total = expires - vip["since"]; passed = now - vip["since"]
        pct = max(0, min(100, int(passed / total * 100))) if total > 0 else 100
        bar = "█" * (pct // 10) + "░" * (10 - pct // 10)
        progress_line = f"`{bar}` <b>{pct}%</b>"
    else: progress_line = "`██████████` <b>100%</b>"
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

async def set_nick_emoji(user_id, mode):
    extra = await db.kv_get(f"vip_extra:{user_id}", {})
    extra["nick_emoji"] = None if mode == "off" else mode
    await db.kv_set(f"vip_extra:{user_id}", extra)

async def get_rewards(user_id):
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
async def create_circle(name, owner_id, desc=""):
    circles = await db.kv_get("circles", {})
    key = name.strip().lower()[:20]
    if key in circles: return False
    circles[key] = {"owner": owner_id, "desc": desc[:100], "members": [owner_id], "created": time.time()}
    await db.kv_set("circles", circles); return True

async def join_circle(name, user_id):
    circles = await db.kv_get("circles", {})
    key = name.strip().lower()
    if key not in circles: return False
    if user_id not in circles[key]["members"]:
        circles[key]["members"].append(user_id); await db.kv_set("circles", circles)
    return True

async def leave_circle(name, user_id):
    circles = await db.kv_get("circles", {})
    key = name.strip().lower()
    if key in circles and user_id in circles[key]["members"]:
        circles[key]["members"].remove(user_id); await db.kv_set("circles", circles); return True
    return False

async def add_bookmark(user_id, text):
    bms = await db.kv_get(f"bookmarks:{user_id}", [])
    bms.append({"text": text[:200], "time": time.time()})
    await db.kv_set(f"bookmarks:{user_id}", bms[-50:])

# ================= МУТ =================
async def mute_user(chat_id, user_id, seconds):
    until = int(time.time()) + max(60, seconds)
    try:
        await bot.restrict_chat_member(chat_id, user_id, permissions=ChatPermissions(can_send_messages=False), until_date=until)
        return True
    except Exception as e: logger.warning("mute error: %s", e); return False

async def unmute_user(chat_id, user_id):
    try:
        await bot.restrict_chat_member(chat_id, user_id, permissions=ChatPermissions(can_send_messages=True, can_send_media_messages=True, can_send_other_messages=True, can_add_web_page_previews=True))
        return True
    except Exception as e: logger.warning("unmute error: %s", e); return False

# ================= АВТОЗАДАЧИ =================
async def auto_remove_warns_task():
    while True:
        try: await db.auto_remove_old_warns(WARN_AUTO_REMOVE_DAYS)
        except Exception as e: logger.warning("[AUTO-WARN] %s", e)
        await asyncio.sleep(600)

async def auto_remove_vip_task():
    while True:
        try: await db.auto_remove_expired_vip()
        except Exception as e: logger.warning("[AUTO-VIP] %s", e)
        await asyncio.sleep(3600)

async def cleanup_pending_reply_task():
    while True:
        now = time.time()
        for mod_id in list(pending_reply.keys()):
            _, ts = pending_reply[mod_id]
            if now - ts > REPLY_TIMEOUT: pending_reply.pop(mod_id, None)
        await asyncio.sleep(120)

async def check_auto_vip(user, chat_id=None):
    if not AUTO_VIP_ENABLED: return
    if await is_vip(user.id) or await db.auto_vip_given(user.id): return
    if len(await db.get_messages(user.id)) < AUTO_VIP_MESSAGES: return
    name = user.first_name or user.username or f"ID {user.id}"
    await db.add_vip(user.id, AUTO_VIP_LEVEL, name, AUTO_VIP_DAYS, bot.id, "🎁 Авто-VIP")
    await db.mark_auto_vip(user.id)
    info = VIP_LEVELS.get(AUTO_VIP_LEVEL, VIP_LEVELS[DEFAULT_VIP])
    if chat_id:
        try: await bot.send_message(chat_id, f"🎉 <b>ПОЗДРАВЛЯЕМ!</b>\n\n👤 <b>{html.quote(name)}</b> достиг <b>{AUTO_VIP_MESSAGES}</b> сообщений!\n\n{info['emoji']} <b>VIP {info['name']}</b> на <b>{AUTO_VIP_DAYS} дн.</b>\n📋 Карточка: <code>/myvip</code>")
        except Exception: pass

async def handle_spam(message):
    if not ANTISPAM_ENABLED: return False
    user_id = message.from_user.id
    if await is_mod(message.from_user) or await is_vip(user_id): return False
    now = time.time()
    timestamps = [t for t in SPAM_TRACK.get(user_id, []) if now - t <= SPAM_WINDOW]
    timestamps.append(now)
    SPAM_TRACK[user_id] = timestamps
    if len(timestamps) > SPAM_LIMIT:
        count = await db.add_warn(user_id, "Спам", 0, "🛡️ Антиспам")
        if count >= SPAM_WARNS_TO_MUTE:
            ok = await mute_user(message.chat.id, user_id, SPAM_MUTE_SECONDS)
            await db.clear_warns(user_id)
            if ok: await message.answer(f"🔇 {html.quote(message.from_user.first_name)} замучен на 1 час за спам.")
        else: await message.answer(f"⚠️ {html.quote(message.from_user.first_name)}, не спамь! Варн {count}/{SPAM_WARNS_TO_MUTE}.")
        SPAM_TRACK[user_id] = []
        return True
    return False

# ================= МЕНЮ =================
def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📦 APK OBB", url=CHANNEL), InlineKeyboardButton(text="💬 Чатик", url=CHAT)],
        [InlineKeyboardButton(text="📚 Туториалы", url=TUTORIALS), InlineKeyboardButton(text="🎮 Приватный софт", url=PRIVATE_SOFT)],
        [InlineKeyboardButton(text="💎 VIP", callback_data="vip_menu"), InlineKeyboardButton(text="💡 Предложение", callback_data="suggest")],
        [InlineKeyboardButton(text="⚙️ Настройки", callback_data="settings"), InlineKeyboardButton(text="👑 Владелец", url=OWNER)],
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
        [InlineKeyboardButton(text="💎 Мой VIP", callback_data="vip_my"), InlineKeyboardButton(text="👥 Все VIP", callback_data="vip_list")],
        [InlineKeyboardButton(text="🏆 VIP-топ", callback_data="vip_top")],
        [InlineKeyboardButton(text="📖 О VIP", callback_data="vip_info")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_menu")],
    ])

def region_menu(region):
    files = FILES[region]; buttons, row = [], []
    for name, url in files.items():
        row.append(InlineKeyboardButton(text=f"📥 {region} {name}", url=url))
        if len(row) == 2: buttons.append(row); row = []
    if row: buttons.append(row)
    buttons.append([InlineKeyboardButton(text="◀️ Все версии", callback_data="versions_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def versions_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇻🇳 VN 32", url=FILES["VN"]["32 APK"]), InlineKeyboardButton(text="🇻🇳 VN 64", url=FILES["VN"]["64 APK"])],
        [InlineKeyboardButton(text="🌎 GL 32", url=FILES["GL"]["32 APK"]), InlineKeyboardButton(text="🌎 GL 64", url=FILES["GL"]["64 APK"])],
        [InlineKeyboardButton(text="🇰🇷 KR 32", url=FILES["KR"]["32 APK"]), InlineKeyboardButton(text="🇰🇷 KR 64", url=FILES["KR"]["64 APK"])],
        [InlineKeyboardButton(text="🌍 LIGHT 32", url=FILES["LIGHT"]["32 APK"]), InlineKeyboardButton(text="🌍 LIGHT 64", url=FILES["LIGHT"]["64 APK"])],
        [InlineKeyboardButton(text="🌏 TW 32", url=FILES["TW"]["32 APK"]), InlineKeyboardButton(text="🌏 TW 64", url=FILES["TW"]["64 APK"])],
        [InlineKeyboardButton(text="📦 KR OBB", callback_data="kr_obb")],
    ])

def video_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📹 Установка APK+OBB", url=VIDEOS["установка"]), InlineKeyboardButton(text="🎮 Обзор", url=VIDEOS["обзор"])],
        [InlineKeyboardButton(text="📚 Туториал", url=VIDEOS["туториал"])],
    ])

def reply_kb(user_id):
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✉️ Ответить", callback_data=f"reply_{user_id}")]])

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

async def _resolve_target(message, allow_self=False):
    if message.reply_to_message:
        target = message.reply_to_message.from_user
        parts = message.text.split(maxsplit=1)
        reason = parts[1].strip() if len(parts) > 1 else None
        return target.id, target.username or target.first_name, reason
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        if allow_self: return message.from_user.id, message.from_user.username or message.from_user.first_name, None
        await message.answer("⚠️ Ответь на сообщение, укажи @username или ID.")
        return None, None, None
    arg = parts[1].strip(); reason = parts[2].strip() if len(parts) > 2 else None
    if arg.isdigit(): return int(arg), f"ID {arg}", reason
    if arg.startswith("@"):
        username = arg[1:].lower(); found = await find_id_by_username(username)
        if found: return found, f"@{username}", reason
        await message.answer("⚠️ Пользователь не найден."); return None, None, None
    await message.answer("⚠️ Укажи @username или ID, либо ответь на сообщение.")
    return None, None, None

@dp.message(Command("start"))
async def cmd_start(message):
    if message.chat.type == "channel": return
    not_subbed = await check_subscriptions(message.from_user.id)
    if not_subbed:
        await message.answer("🔒 <b>Для доступа нужно подписаться на каналы:</b>", reply_markup=sub_keyboard(not_subbed)); return
    vip = await get_vip(message.from_user.id)
    vip_line = f"\n{get_vip_level_info(vip)['emoji']} <b>VIP {get_vip_level_info(vip)['name']}</b>" if vip else ""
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
async def cmd_help(message):
    if message.chat.type == "channel": return
    await message.answer(
        "❓ <b>Помощь</b>\n\n📦 <b>Поиск файлов:</b>\n"
        "• <code>!гл</code> — глобальная версия\n• <code>!вн</code> — Вьетнам\n"
        "• <code>!кр</code> — Корея/Япония\n• <code>!лайт</code> — лёгкая версия\n• <code>!тв</code> — Тайвань\n\n"
        "📱 <b>Все версии:</b> /versions\n📚 <b>Инструкции:</b> /video\n"
        "💡 <b>Предложение:</b> /предложение\n🏆 <b>Топ:</b> /топ день, /топ неделя, /топ месяц\n"
        "🚫 <b>Автомуть 18+:</b> /автомуть вкл/выкл\n"
        "⚠️ <b>Варны:</b> /warn, /unwarn, /warns, /варнлист\n"
        "💎 <b>VIP:</b> /vip, /unvip, /myvip, /viplist, /viptop\n"
        "📊 <b>Профиль:</b> /profile (или «Кто я»)\n🎮 <b>XP и уровень:</b> /xp\n"
        "🏆 <b>Достижения:</b> /achievements\n🏅 <b>Бейджи:</b> /badges\n"
        "👤 <b>Публичный профиль:</b> /u @user\n⚔️ <b>Сравнение:</b> /compare @user1 @user2\n"
        "👥 <b>Кружки:</b> /circle\n🔖 <b>Закладки:</b> /bookmark\n"
        "✨ <b>Привилегии:</b> /привилегии\n📖 <b>Все команды:</b> /команды\n"
        "👮 <b>Модераторы:</b> /модераторы\n📞 <b>Контакты:</b> /contacts\n"
        "📜 <b>Правила:</b> /rules\n\n❓ Не понял вопрос? Напиши обычными словами — передам админам.",
        reply_markup=main_menu(),
    )

@dp.message(Command("ping", "пинг"))
async def cmd_ping(message):
    if message.chat.type == "channel": return
    await message.answer("🏓 <b>Pong!</b> Бот работает.")

@dp.message(Command("myvip", "мойвип"))
async def cmd_myvip(message):
    if message.chat.type == "channel": return
    vip = await get_vip(message.from_user.id)
    if not vip:
        await message.answer(f"💎 <b>У тебя нет VIP-статуса</b>\n\nVIP выдаётся администрацией.\n🎁 Или автоматически за <b>{AUTO_VIP_MESSAGES}</b> сообщений!"); return
    await message.answer(await format_vip_card(message.from_user.id, message.from_user.username or "", message.from_user.first_name or ""))

# ================= HEALTHCHECK ДЛЯ RAILWAY =================
async def handle_ping(request):
    return web.Response(text="Bot is alive")

async def start_web():
    app = web.Application()
    app.router.add_get("/", handle_ping)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    logger.info("Healthcheck server started on port %s", PORT)

# ================= ЗАПУСК =================
async def main():
    await db.connect()
    global ANTISPAM_ENABLED, LINK_FILTER_ENABLED
    antispam = await db.kv_get("antispam")
    if antispam is not None: ANTISPAM_ENABLED = bool(antispam)
    lf = await db.kv_get("link_filter")
    if lf is not None: LINK_FILTER_ENABLED = bool(lf)

    await start_web()  # ← Healthcheck для Railway
    await bot.delete_webhook(drop_pending_updates=True)
    me = await bot.get_me()
    logger.info("Бот запущен: @%s", me.username)

    asyncio.create_task(auto_remove_warns_task())
    asyncio.create_task(auto_remove_vip_task())
    asyncio.create_task(cleanup_pending_reply_task())

    try:
        await dp.start_polling(bot, allowed_updates=["message", "callback_query", "chat_member", "chat_join_request"])
    finally:
        await db.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен")
