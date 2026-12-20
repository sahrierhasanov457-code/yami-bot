import asyncio
import time
import json
import os
import re
import random
from aiogram import Bot, Dispatcher, F, html
from aiogram.filters import Command
from aiogram.types import (
    Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery,
    ChatPermissions, ChatMemberUpdated, BufferedInputFile
)
from aiogram.enums import ChatMemberStatus

# ================= НАСТРОЙКИ =================
BOT_TOKEN = "9133950532:AAGVc3g2DtqdAUIwuTBWrEWHGaFk7rLLfEo"
BOT_USERNAME = "YamiSupportBot"
MAIN_ADMIN = 6651162202

CHANNEL = "https://t.me/pubgmobileapkobbofficial"
CHAT = "https://t.me/+tAXgewTlgRQ5MWQy"
TUTORIALS = "https://t.me/+Whd60yxMt2IwN2My"
PRIVATE_SOFT = "https://t.me/+ccZ9dbiyxl40NWFi"
OWNER = "https://t.me/yami_owner"
MANAGER = "https://t.me/TTBUBLIKI"

# ================= FORCE SUB =================
FORCE_CHANNELS = [
    (-1005609495041, "https://t.me/+tAXgewTlgRQ5MWQy"),
    (-1002302737947, "https://t.me/+xsi1XVDuzFk5NmI6"),
    (-1005981948562, "https://t.me/+4rrCTX72i-RhZTVi"),
]
PRIVATE_CHANNEL_ID = -1005609495041
PRIVATE_CHANNEL_LINK = "https://t.me/+tAXgewTlgRQ5MWQy"
# ==============================================

DATA_FILE = "data.json"
STATS_FILE = "stats.json"
WARNS_FILE = "warns.json"
VIP_FILE = "vip.json"
MRP_FILE = "mrp.json"
PROFILE_FILE = "profiles.json"
CIRCLES_FILE = "circles.json"
BOOKMARKS_FILE = "bookmarks.json"
XP_FILE = "xp.json"
ACHIEVEMENTS_FILE = "achievements.json"
BADGES_FILE = "badges.json"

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
    re.IGNORECASE
)

ANTISPAM_ENABLED = True
SPAM_LIMIT = 3
SPAM_WINDOW = 3
SPAM_WARNS_TO_MUTE = 3
SPAM_MUTE_SECONDS = 3600

# XP система
XP_PER_MESSAGE = 5
XP_LEVEL_BASE = 100
XP_LEVEL_MULTIPLIER = 1.5
MAX_LEVEL = 100

# Роли за уровни (название роли: уровень)
AUTO_ROLES = {
    "Новичок": 5,
    "Активный": 15,
    "Ветеран": 30,
    "Легенда": 50,
}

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

VIDEOS = {"установка": TUTORIALS, "туториал": TUTORIALS, "обзор": CHANNEL}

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
pending_suggestion = set()
QUESTIONS = []
SUGGESTIONS = []
USER_CACHE = {}
SPAM_TRACK = {}

DEFAULT_DATA = {
    "mods": {},
    "rules": (
        "📜 <b>Правила чата:</b>\n\n"
        "1️⃣ Без спама и рекламы\n"
        "2️⃣ Без оскорблений\n"
        "3️⃣ Вопросы — по теме\n"
        "4️⃣ Ссылки запрещены (мут 24ч)"
    ),
    "welcome": (
        "👋 <b>Привет, {name}!</b>\n\n"
        "Добро пожаловать в <b>Chatik YAMI</b> 🎮\n\n"
        "📌 Навигация — в закреплённом сообщении.\n"
        "❓ Вопросы — в личке боту @YamiSupportBot."
    ),
    "antispam": True,
}


def load_json(path, default=None):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {} if default is None else default
    return {} if default is None else default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


DATA = load_json(DATA_FILE, DEFAULT_DATA.copy())
for k, v in [("mods", {}), ("antispam", True), ("rules", DEFAULT_DATA["rules"]), ("welcome", DEFAULT_DATA["welcome"])]:
    if k not in DATA:
        DATA[k] = v
for k, v in list(DATA["mods"].items()):
    if isinstance(v, int):
        DATA["mods"][k] = {"level": v, "name": ""}
    elif isinstance(v, dict):
        DATA["mods"][k]["level"] = int(v.get("level", 0))

ANTISPAM_ENABLED = bool(DATA.get("antispam", True))
STATS = load_json(STATS_FILE)
STATS.pop("yami_owner_fake", None)
VIP = load_json(VIP_FILE)
MRP = load_json(MRP_FILE)
PROFILES = load_json(PROFILE_FILE)
CIRCLES = load_json(CIRCLES_FILE)
BOOKMARKS = load_json(BOOKMARKS_FILE)
WARNS = load_json(WARNS_FILE)
XP = load_json(XP_FILE)
ACHIEVEMENTS = load_json(ACHIEVEMENTS_FILE)
BADGES = load_json(BADGES_FILE)

for _k, _v in list(WARNS.items()):
    if isinstance(_v, int):
        WARNS[_k] = [{"reason": "Спам/нарушение (старый варн)", "time": time.time(), "mod": 0, "mod_name": "Система"}] * _v
save_json(WARNS_FILE, WARNS)


def save_data(): save_json(DATA_FILE, DATA)
def save_stats(): save_json(STATS_FILE, STATS)
def save_vip(): save_json(VIP_FILE, VIP)
def save_mrp(): save_json(MRP_FILE, MRP)
def save_profiles(): save_json(PROFILE_FILE, PROFILES)
def save_circles(): save_json(CIRCLES_FILE, CIRCLES)
def save_bookmarks(): save_json(BOOKMARKS_FILE, BOOKMARKS)
def save_warns(): save_json(WARNS_FILE, WARNS)
def save_xp(): save_json(XP_FILE, XP)
def save_achievements(): save_json(ACHIEVEMENTS_FILE, ACHIEVEMENTS)
def save_badges(): save_json(BADGES_FILE, BADGES)


# ================= ПРАВА =================
def get_mod_info(username: str):
    for u, info in DATA["mods"].items():
        if u.lower() == username.lower(): return info
    return None


def get_level(user) -> int:
    if user.id == MAIN_ADMIN: return 6
    username = (user.username or "").lower()
    if username:
        info = get_mod_info(username)
        if info: return int(info.get("level", 0))
    return 0


def is_mod(user) -> bool: return get_level(user) >= 1
def can_add_mods(user) -> bool: return get_level(user) >= 4
def can_edit_content(user) -> bool: return get_level(user) >= 5
def can_mute(user) -> bool: return get_level(user) >= 2
def can_ban(user) -> bool: return get_level(user) >= 3
def can_vip(user) -> bool: return get_level(user) >= 4


def find_id_by_username(username: str):
    uname = username.lower().lstrip("@")
    if uname in USER_CACHE: return USER_CACHE[uname]
    for q in QUESTIONS:
        if (q.get("username") or "").lower() == uname: return q["id"]
    return None


# ================= FORCE SUB =================
async def check_subscriptions(user_id: int) -> list:
    if user_id == MAIN_ADMIN:
        return []
    user_info = PROFILES.get(str(user_id), {})
    username = (user_info.get("username") or "").lower()
    if username and get_mod_info(username):
        return []
    not_subbed = []
    for chat_id, url in FORCE_CHANNELS:
        try:
            member = await bot.get_chat_member(chat_id, user_id)
            if member.status not in ("member", "administrator", "creator"):
                not_subbed.append((chat_id, url))
        except Exception:
            not_subbed.append((chat_id, url))
    return not_subbed


def sub_keyboard(not_subbed):
    kb = []
    for i, (chat_id, url) in enumerate(not_subbed, 1):
        kb.append([InlineKeyboardButton(text=f"📢 Подписаться на канал #{i}", url=url)])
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
    await callback.message.answer(text, parse_mode="HTML")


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
        except Exception:
            pass
    else:
        try:
            await bot.send_message(
                user_id,
                "🔒 <b>Для одобрения заявки подпишись на каналы:</b>",
                reply_markup=sub_keyboard(not_subbed),
                parse_mode="HTML"
            )
        except Exception:
            pass


# ================= XP / УРОВНИ =================
def get_xp(user_id: int) -> int:
    return XP.get(str(user_id), 0)


def add_xp(user_id: int, amount: int) -> int:
    uid = str(user_id)
    XP[uid] = XP.get(uid, 0) + amount
    save_xp()
    return XP[uid]


def get_level_xp(user_id: int) -> int:
    xp = get_xp(user_id)
    lvl = 1
    need = XP_LEVEL_BASE
    total_need = 0
    while lvl < MAX_LEVEL and xp >= total_need + need:
        total_need += need
        lvl += 1
        need = int(need * XP_LEVEL_MULTIPLIER)
    return lvl


def get_level_progress(user_id: int) -> tuple:
    """Возвращает (уровень, текущий_xp, нужный_xp, прогресс_%)"""
    xp = get_xp(user_id)
    lvl = 1
    need = XP_LEVEL_BASE
    total_need = 0
    while lvl < MAX_LEVEL and xp >= total_need + need:
        total_need += need
        lvl += 1
        need = int(need * XP_LEVEL_MULTIPLIER)
    current = xp - total_need
    pct = min(100, int(current / need * 100)) if need > 0 else 100
    return lvl, current, need, pct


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


def check_achievements(user_id: int) -> list:
    """Проверяет и выдаёт новые достижения. Возвращает список новых."""
    uid = str(user_id)
    if uid not in ACHIEVEMENTS:
        ACHIEVEMENTS[uid] = []
    earned = ACHIEVEMENTS[uid]
    new_ones = []

    stat = STATS.get(uid, {})
    total = len(stat.get("messages", []))
    lvl = get_level_xp(user_id)
    vip = is_vip(user_id)
    warns = len(WARNS.get(uid, []))
    rep = PROFILES.get(uid, {}).get("reputation", 0)

    def add(code):
        if code not in earned:
            earned.append(code)
            new_ones.append(code)

    if total >= 1: add("first_msg")
    if total >= 100: add("100_msg")
    if total >= 500: add("500_msg")
    if total >= 1000: add("1000_msg")
    if total >= 5000: add("5000_msg")
    if lvl >= 10: add("lvl_10")
    if lvl >= 25: add("lvl_25")
    if lvl >= 50: add("lvl_50")
    if vip: add("vip")
    if warns == 0 and total >= 50: add("clean_rep")
    if rep >= 10: add("rep_10")

    if new_ones:
        save_achievements()
    return new_ones


def format_achievements(user_id: int) -> str:
    uid = str(user_id)
    earned = ACHIEVEMENTS.get(uid, [])
    text = f"🏆 <b>Достижения</b>\n\n"
    for code, info in ACHIEVEMENT_LIST.items():
        if code in earned:
            text += f"{info['emoji']} <b>{info['name']}</b> — {info['desc']}\n"
        else:
            text += f"🔒 <s>{info['name']}</s> — {info['desc']}\n"
    text += f"\n📊 Получено: <b>{len(earned)}/{len(ACHIEVEMENT_LIST)}</b>"
    return text


# ================= БЕЙДЖИ =================
def add_badge(user_id: int, badge: str, mod_id: int, mod_name: str):
    uid = str(user_id)
    BADGES.setdefault(uid, [])
    if any(b["badge"] == badge for b in BADGES[uid]):
        return False
    BADGES[uid].append({
        "badge": badge,
        "time": time.time(),
        "mod": mod_id,
        "mod_name": mod_name,
    })
    save_badges()
    return True


def remove_badge(user_id: int, badge: str):
    uid = str(user_id)
    if uid in BADGES:
        BADGES[uid] = [b for b in BADGES[uid] if b["badge"] != badge]
        if not BADGES[uid]:
            BADGES.pop(uid, None)
        save_badges()
        return True
    return False


def get_badges(user_id: int) -> list:
    return BADGES.get(str(user_id), [])


def format_badges(user_id: int) -> str:
    badges = get_badges(user_id)
    if not badges:
        return "🏅 <b>Бейджи</b>\n\n📭 Пока нет бейджей."
    text = "🏅 <b>Бейджи</b>\n\n"
    for b in badges:
        t = time.strftime("%d.%m.%Y", time.localtime(b["time"]))
        text += f"🏅 <b>{html.quote(b['badge'])}</b>\n   📅 {t} • 👮 {html.quote(b['mod_name'])}\n"
    return text


# ================= ПРОФИЛЬ =================
def get_profile(user_id: int):
    uid = str(user_id)
    if uid not in PROFILES:
        now = time.time()
        PROFILES[uid] = {
            "first_seen": now, "last_active": now,
            "reputation": 0, "desc": "", "username": "",
            "name": "", "photo_id": None,
        }
        save_profiles()
    return PROFILES[uid]


def update_profile_activity(user_id: int, username: str = "", name: str = "", photo_id: str = None):
    uid = str(user_id)
    if uid not in PROFILES:
        get_profile(user_id)
    PROFILES[uid]["last_active"] = time.time()
    if username: PROFILES[uid]["username"] = username
    if name: PROFILES[uid]["name"] = name
    if photo_id: PROFILES[uid]["photo_id"] = photo_id
    save_profiles()


def record_message(user):
    uid = str(user.id)
    if uid not in STATS:
        STATS[uid] = {"name": user.first_name, "username": user.username or "", "messages": []}
    STATS[uid]["name"] = user.first_name
    STATS[uid]["username"] = user.username or ""
    STATS[uid]["messages"].append(time.time())
    if len(STATS[uid]["messages"]) > 5000:
        STATS[uid]["messages"] = STATS[uid]["messages"][-5000:]
    save_stats()
    update_profile_activity(user.id, user.username or "", user.first_name or "")
    # XP
    add_xp(user.id, XP_PER_MESSAGE)
    # Достижения
    new_ach = check_achievements(user.id)
    return new_ach


def top_by_period(period: str, limit: int = 10, vip_only: bool = False):
    now = time.time()
    if period == "day": start = now - 86400
    elif period == "week": start = now - 7 * 86400
    elif period == "month": start = now - 30 * 86400
    else: start = 0
    merged = {}
    for uid, info in STATS.items():
        if vip_only and not is_vip(int(uid)): continue
        username = (info.get("username") or "").lower()
        name = info.get("name", "")
        key = username if username else uid
        count = sum(1 for t in info["messages"] if t >= start)
        if count <= 0: continue
        if key in merged: merged[key]["count"] += count
        else: merged[key] = {"count": count, "name": name, "username": username, "uid": uid}
    result = [(v["count"], v["name"], v["username"], v["uid"]) for v in merged.values()]
    result.sort(reverse=True)
    return result[:limit]


def build_activity_chart(user_id: int) -> str:
    stat = STATS.get(str(user_id), {})
    msgs = stat.get("messages", [])
    now = time.time()
    by_day = {}
    for t in msgs:
        day = time.strftime("%Y-%m-%d", time.localtime(t))
        by_day[day] = by_day.get(day, 0) + 1
    last_days = []
    for i in range(6, -1, -1):
        d = time.strftime("%Y-%m-%d", time.localtime(now - i * 86400))
        last_days.append((d, by_day.get(d, 0)))
    max_val = max((c for _, c in last_days), default=1) or 1
    lines = []
    for d, c in last_days:
        bar = "█" * min(10, int(c / max_val * 10)) if c > 0 else "·"
        lines.append(f"{d[5:]} {bar:<10} {c}")
    return "\n".join(lines)


# ================= VIP =================
def get_vip(user_id: int):
    vip = VIP.get(str(user_id))
    if not vip: return None
    if vip.get("expires", 0) and time.time() > vip["expires"]:
        VIP.pop(str(user_id), None)
        save_vip()
        return None
    return vip


def is_vip(user_id: int) -> bool:
    return get_vip(user_id) is not None


def add_vip(user_id: int, level: str, name: str, days: int, mod_id: int, mod_name: str):
    if level not in VIP_LEVELS: level = DEFAULT_VIP
    now = time.time()
    VIP[str(user_id)] = {
        "level": level, "name": name, "since": now,
        "expires": now + days * 86400, "mod": mod_id, "mod_name": mod_name,
    }
    save_vip()


def remove_vip(user_id: int) -> bool:
    uid = str(user_id)
    if uid in VIP:
        VIP.pop(uid, None)
        save_vip()
        return True
    return False


def get_vip_level_info(vip):
    if not vip: return None
    return VIP_LEVELS.get(vip.get("level", DEFAULT_VIP), VIP_LEVELS[DEFAULT_VIP])


def format_time_left(expires: int) -> str:
    if not expires: return "♾ <b>Навсегда</b>"
    left = expires - time.time()
    if left <= 0: return "⌛ <b>Истёк</b>"
    days = int(left // 86400)
    hours = int((left % 86400) // 3600)
    minutes = int((left % 3600) // 60)
    parts = []
    if days > 0: parts.append(f"<b>{days}</b> дн.")
    if hours > 0: parts.append(f"<b>{hours}</b> ч.")
    if minutes > 0 and days == 0: parts.append(f"<b>{minutes}</b> мин.")
    return "⏳ " + " ".join(parts) if parts else "⏳ <b>0</b> мин."


def format_vip_card(user_id: int, username: str = "", first_name: str = "") -> str:
    vip = get_vip(user_id)
    if not vip: return ""
    info = get_vip_level_info(vip)
    name = vip.get("name") or first_name or username or f"ID {user_id}"
    stat = STATS.get(str(user_id), {})
    msg_total = len(stat.get("messages", []))
    now = time.time()
    msgs_day = sum(1 for t in stat.get("messages", []) if now - t <= 86400)
    msgs_week = sum(1 for t in stat.get("messages", []) if now - t <= 7 * 86400)
    msgs_month = sum(1 for t in stat.get("messages", []) if now - t <= 30 * 86400)
    warns_count = len(WARNS.get(str(user_id), []))
    since = time.strftime("%d.%m.%Y", time.localtime(vip.get("since", 0)))
    expires = vip.get("expires", 0)
    expires_str = time.strftime("%d.%m.%Y", time.localtime(expires)) if expires else "♾"
    time_left = format_time_left(expires)
    lvl = 0
    if user_id == MAIN_ADMIN: lvl = 6
    elif username:
        mi = get_mod_info(username)
        if mi: lvl = int(mi.get("level", 0))
    rank_line = RANKS.get(lvl, "👤 Пользователь")
    if expires and vip.get("since"):
        total = expires - vip["since"]
        passed = now - vip["since"]
        pct = max(0, min(100, int(passed / total * 100))) if total > 0 else 100
        filled = pct // 10
        bar = "█" * filled + "░" * (10 - filled)
        progress_line = f"`{bar}` <b>{pct}%</b>"
    else:
        progress_line = "`██████████` <b>100%</b>"
    username_str = f"@{html.quote(username)}" if username else "—"
    title_line = f"\n🏷 <b>Титул:</b> {html.quote(vip.get('title', '—'))}" if vip.get("title") else ""
    return (
        f"💎 <b>YAMI VIP</b>\n\n"
        f"👤 <b>{html.quote(name)}</b>\n"
        f"📛 {username_str} • 🆔 <code>{user_id}</code>\n\n"
        f"🎖 <b>Статус:</b> {info['emoji']} {info['name']}\n"
        f"👑 <b>Ранг:</b> {rank_line}{title_line}\n\n"
        f"⏰ <b>Срок действия:</b>\n"
        f"📅 Выдан: {since}\n"
        f"📅 До: {expires_str}\n"
        f"{time_left}\n"
        f"{progress_line}\n\n"
        f"💬 <b>Активность:</b>\n"
        f"📊 Всего: {msg_total}\n"
        f"📅 День: {msgs_day} • 📆 Неделя: {msgs_week} • 🗓 Месяц: {msgs_month}\n\n"
        f"📝 <b>Варнов:</b> {warns_count}\n"
        f"👮 <b>Выдал VIP:</b> {html.quote(vip.get('mod_name', '—'))}\n\n"
        f"✨ <i>Спасибо за поддержку YAMI!</i>"
    )


def set_nick_emoji(user_id: int, mode: str):
    uid = str(user_id)
    vip = VIP.get(uid)
    if not vip: return
    if mode == "off": vip.pop("nick_emoji", None)
    else: vip["nick_emoji"] = mode
    save_vip()


def get_rewards(user_id: int):
    stat = STATS.get(str(user_id), {})
    total = len(stat.get("messages", []))
    vip = is_vip(user_id)
    warns = len(WARNS.get(str(user_id), []))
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
def create_circle(name: str, owner_id: int, desc: str = ""):
    key = name.strip().lower()[:20]
    if key in CIRCLES: return False
    CIRCLES[key] = {"owner": owner_id, "desc": desc[:100], "members": [owner_id], "created": time.time()}
    save_circles()
    return True


def join_circle(name: str, user_id: int):
    key = name.strip().lower()
    if key not in CIRCLES: return False
    if user_id not in CIRCLES[key]["members"]:
        CIRCLES[key]["members"].append(user_id)
        save_circles()
    return True


def leave_circle(name: str, user_id: int):
    key = name.strip().lower()
    if key in CIRCLES and user_id in CIRCLES[key]["members"]:
        CIRCLES[key]["members"].remove(user_id)
        save_circles()
        return True
    return False


def add_bookmark(user_id: int, text: str):
    uid = str(user_id)
    BOOKMARKS.setdefault(uid, [])
    BOOKMARKS[uid].append({"text": text[:200], "time": time.time()})
    save_bookmarks()


# ================= ВАРНЫ =================
def add_warn(user_id: int, reason: str, mod_id: int, mod_name: str):
    uid = str(user_id)
    WARNS.setdefault(uid, [])
    WARNS[uid].append({"reason": reason, "time": time.time(), "mod": mod_id, "mod_name": mod_name})
    save_warns()
    return len(WARNS[uid])


def remove_last_warn(user_id: int):
    uid = str(user_id)
    if uid not in WARNS or not WARNS[uid]: return False
    WARNS[uid].pop()
    if not WARNS[uid]: WARNS.pop(uid, None)
    save_warns()
    return True


def clear_all_warns(user_id: int):
    uid = str(user_id)
    if uid in WARNS:
        WARNS.pop(uid, None)
        save_warns()
        return True
    return False


def get_user_warns(user_id: int):
    return WARNS.get(str(user_id), [])


# ================= МУТ =================
async def mute_user(chat_id: int, user_id: int, seconds: int):
    try:
        await bot.restrict_chat_member(
            chat_id, user_id,
            permissions=ChatPermissions(can_send_messages=False),
            until_date=int(time.time()) + seconds
        )
        return True
    except Exception as e:
        print(f"MUTE ERROR: {e}")
        return False


async def unmute_user(chat_id: int, user_id: int):
    try:
        await bot.restrict_chat_member(
            chat_id, user_id,
            permissions=ChatPermissions(
                can_send_messages=True, can_send_media_messages=True,
                can_send_other_messages=True, can_add_web_page_previews=True
            )
        )
        return True
    except Exception as e:
        print(f"UNMUTE ERROR: {e}")
        return False


async def mute_user_24h(chat_id: int, user_id: int):
    return await mute_user(chat_id, user_id, MUTE_SECONDS)


# ================= АВТОЗАДАЧИ =================
async def auto_remove_warns_task():
    while True:
        try:
            now = time.time()
            changed = False
            for uid in list(WARNS.keys()):
                warns = WARNS.get(uid, [])
                new_warns = [w for w in warns if now - w.get("time", 0) < WARN_AUTO_REMOVE_DAYS * 86400]
                if len(new_warns) != len(warns):
                    changed = True
                    if new_warns: WARNS[uid] = new_warns
                    else: WARNS.pop(uid, None)
            if changed: save_warns()
        except Exception as e:
            print(f"[AUTO-WARN] ERROR: {e}")
        await asyncio.sleep(600)


async def auto_remove_vip_task():
    while True:
        try:
            now = time.time()
            changed = False
            for uid in list(VIP.keys()):
                vip = VIP.get(uid, {})
                if vip.get("expires", 0) and now > vip["expires"]:
                    VIP.pop(uid, None)
                    changed = True
            if changed: save_vip()
        except Exception as e:
            print(f"[AUTO-VIP] ERROR: {e}")
        await asyncio.sleep(3600)


async def check_auto_vip(user, chat_id: int = None):
    if not AUTO_VIP_ENABLED or is_vip(user.id): return
    uid = str(user.id)
    stat = STATS.get(uid, {})
    if len(stat.get("messages", [])) < AUTO_VIP_MESSAGES: return
    name = user.first_name or user.username or f"ID {user.id}"
    add_vip(user.id, AUTO_VIP_LEVEL, name, AUTO_VIP_DAYS, bot.id, "🎁 Авто-VIP")
    info = VIP_LEVELS.get(AUTO_VIP_LEVEL, VIP_LEVELS[DEFAULT_VIP])
    if chat_id:
        try:
            await bot.send_message(
                chat_id,
                f"🎉 <b>ПОЗДРАВЛЯЕМ!</b>\n\n"
                f"👤 <b>{html.quote(name)}</b> достиг <b>{AUTO_VIP_MESSAGES}</b> сообщений!\n\n"
                f"{info['emoji']} <b>VIP {info['name']}</b> на <b>{AUTO_VIP_DAYS} дн.</b>\n"
                f"📋 Карточка: <code>/myvip</code>",
                parse_mode="HTML"
            )
        except Exception: pass
    try:
        await bot.send_message(
            user.id,
            f"🎉 <b>Ты получил VIP!</b>\n\n"
            f"За <b>{AUTO_VIP_MESSAGES}</b> сообщений в чате YAMI\n"
            f"тебе выдан {info['emoji']} <b>VIP {info['name']}</b> на <b>{AUTO_VIP_DAYS} дн.</b>\n"
            f"📋 Проверь: /myvip",
            parse_mode="HTML"
        )
    except Exception: pass


# ================= АВТО-РОЛИ =================
async def give_auto_roles(chat_id: int, user_id: int, member: ChatMemberUpdated = None):
    """Выдаёт роли по уровню активности."""
    lvl = get_level_xp(user_id)
    try:
        member = await bot.get_chat_member(chat_id, user_id)
        current_roles = set()
        for role in member.roles if hasattr(member, 'roles') else []:
            current_roles.add(role.name)
    except Exception:
        return
    for role_name, need_lvl in AUTO_ROLES.items():
        if lvl >= need_lvl and role_name not in current_roles:
            try:
                await bot.promote_chat_member(chat_id, user_id, can_send_messages=True) if False else None
                role = discord_utils_get_role if False else None
            except Exception:
                pass


async def handle_spam(message: Message) -> bool:
    if not ANTISPAM_ENABLED: return False
    user_id = message.from_user.id
    if is_mod(message.from_user) or is_vip(user_id): return False
    now = time.time()
    timestamps = SPAM_TRACK.get(user_id, [])
    timestamps = [t for t in timestamps if now - t <= SPAM_WINDOW]
    timestamps.append(now)
    SPAM_TRACK[user_id] = timestamps
    if len(timestamps) > SPAM_LIMIT:
        count = add_warn(user_id, "Спам", message.from_user.id, message.from_user.first_name or "—")
        if count >= SPAM_WARNS_TO_MUTE:
            ok = await mute_user(message.chat.id, user_id, SPAM_MUTE_SECONDS)
            clear_all_warns(user_id)
            if ok:
                await message.answer(f"🔇 {html.quote(message.from_user.first_name)} замучен на 1 час за спам.", parse_mode="HTML")
        else:
            await message.answer(f"⚠️ {html.quote(message.from_user.first_name)}, не спамь! Варн {count}/{SPAM_WARNS_TO_MUTE}.", parse_mode="HTML")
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
    status = "🟢 ВКЛ" if ANTISPAM_ENABLED else "🔴 ВЫКЛ"
    link_status = "🟢 ВКЛ" if LINK_FILTER_ENABLED else "🔴 ВЫКЛ"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"🛡 Антиспам: {status}", callback_data="toggle_antispam")],
        [InlineKeyboardButton(text=f"🔗 Фильтр ссылок: {link_status}", callback_data="toggle_link")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_menu")],
    ])


def vip_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💎 Мой VIP", callback_data="vip_my"), InlineKeyboardButton(text="👥 Все VIP", callback_data="vip_list")],
        [InlineKeyboardButton(text="🏆 VIP-топ", callback_data="vip_top")],
        [InlineKeyboardButton(text="📖 О VIP", callback_data="vip_info")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_menu")],
    ])


def region_menu(region: str):
    files = FILES[region]
    buttons = []
    row = []
    for name, url in files.items():
        row.append(InlineKeyboardButton(text=f"📥 {region} {name}", url=url))
        if len(row) == 2:
            buttons.append(row)
            row = []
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


def reply_kb(user_id: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✉️ Ответить", callback_data=f"reply_{user_id}")]
    ])


FAQ = {
    "как установить": (
        "📦 <b>Как установить APK + OBB:</b>\n\n"
        "1️⃣ Скачай APK и OBB\n2️⃣ Установи APK\n3️⃣ Распакуй OBB в <code>Android/obb/</code>\n4️⃣ Запусти игру\n\n"
        "🎬 Видео: " + TUTORIALS
    ),
    "как скачать": "📥 Все версии в закрепе канала:\n" + CHANNEL,
    "где скачать": "📥 Все версии в закрепе канала:\n" + CHANNEL,
    "не работает": (
        "⚠️ <b>Проверь:</b>\n\n"
        "• OBB в <code>Android/obb/</code>\n• Версия APK = версии OBB\n• Достаточно места\n\n"
        "Не помогло? " + CHAT
    ),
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


# ================= СТАРТ / ХЕЛП =================
@dp.message(Command("start"))
async def cmd_start(message: Message):
    if message.chat.type == "channel":
        return
    not_subbed = await check_subscriptions(message.from_user.id)
    if not_subbed:
        await message.answer(
            "🔒 <b>Для доступа нужно подписаться на каналы:</b>",
            reply_markup=sub_keyboard(not_subbed),
            parse_mode="HTML"
        )
        return

    vip = get_vip(message.from_user.id)
    vip_line = ""
    if vip:
        info = get_vip_level_info(vip)
        vip_line = f"\n{info['emoji']} <b>VIP {info['name']}</b>"
    lvl_xp = get_level_xp(message.from_user.id)
    await message.answer(
        f"🛡️ <b>YAMI SUPPORT</b>\n\n"
        f"👋 Привет, <b>{html.quote(message.from_user.first_name)}</b>!{vip_line}\n\n"
        f"📊 <b>Твой уровень:</b> {lvl_xp}\n"
        f"Я <b>Yami Support</b> — официальный помощник.\n\n"
        f"📦 <b>APK и OBB:</b> <code>!гл</code> <code>!вн</code> <code>!кр</code> <code>!лайт</code> <code>!тв</code>\n"
        f"📚 <b>Инструкции:</b> «как установить»\n"
        f"❓ <b>Вопросы:</b> в личке боту\n"
        f"💡 <b>Предложения:</b> /предложение\n"
        f"🏆 <b>Топ:</b> /топ день | неделя | месяц\n"
        f"🚫 <b>Автомуть 18+:</b> /автомуть вкл / выкл\n"
        f"⚠️ <b>Варны:</b> /warn /unwarn /warns\n"
        f"💎 <b>VIP:</b> /myvip /viplist /viptop\n\n"
        f"👇 Выбирай раздел ниже",
        reply_markup=main_menu(),
        parse_mode="HTML"
    )


@dp.message(Command("help", "помощь"))
async def cmd_help(message: Message):
    if message.chat.type == "channel":
        return
    await message.answer(
        f"❓ <b>Помощь</b>\n\n"
        f"📦 <b>Поиск файлов:</b>\n"
        f"• <code>!гл</code> — глобальная версия\n"
        f"• <code>!вн</code> — Вьетнам\n"
        f"• <code>!кр</code> — Корея/Япония\n"
        f"• <code>!лайт</code> — лёгкая версия\n"
        f"• <code>!тв</code> — Тайвань\n\n"
        f"📱 <b>Все версии:</b> /versions\n"
        f"📚 <b>Инструкции:</b> /video\n"
        f"💡 <b>Предложение:</b> /предложение\n"
        f"🏆 <b>Топ:</b> /топ день, /топ неделя, /топ месяц\n"
        f"🚫 <b>Автомуть 18+:</b> /автомуть вкл/выкл\n"
        f"⚠️ <b>Варны:</b> /warn, /unwarn, /warns, /варнлист\n"
        f"💎 <b>VIP:</b> /vip, /unvip, /myvip, /viplist, /viptop\n"
        f"📊 <b>Профиль:</b> /profile (или «Кто я»)\n"
        f"🎮 <b>XP и уровень:</b> /xp\n"
        f"🏆 <b>Достижения:</b> /achievements\n"
        f"🏅 <b>Бейджи:</b> /badges\n"
        f"👤 <b>Публичный профиль:</b> /u @user\n"
        f"⚔️ <b>Сравнение:</b> /compare @user1 @user2\n"
        f"👥 <b>Кружки:</b> /circle\n"
        f"🔖 <b>Закладки:</b> /bookmark\n"
        f"✨ <b>Привилегии:</b> /привилегии\n"
        f"📖 <b>Все команды:</b> /команды\n"
        f"👮 <b>Модераторы:</b> /модераторы\n"
        f"📞 <b>Контакты:</b> /contacts\n"
        f"📜 <b>Правила:</b> /rules\n\n"
        f"❓ Не понял вопрос? Напиши обычными словами — передам админам.",
        reply_markup=main_menu(),
        parse_mode="HTML"
    )


@dp.message(Command("команды", "commands", "cmd"))
async def cmd_commands(message: Message):
    if message.chat.type == "channel":
        return
    lvl = get_level(message.from_user)
    text = (
        f"📖 <b>Все команды</b>\n\n"
        f"🌐 <b>Общие:</b>\n"
        f"• /start /help /команды\n"
        f"• /versions /video /contacts /faq /rules /info /ping\n"
        f"• /топ [день|неделя|месяц]\n"
        f"• /предложение /предложения\n"
        f"• /вопросы /модераторы\n"
        f"• /warns /варнлист @user\n"
        f"• /profile /xp /achievements /badges\n"
        f"• /u @user — публичный профиль\n"
        f"• /compare @user1 @user2 — сравнение\n"
        f"• /rewards /привилегии\n"
        f"• /circle /bookmarks\n"
        f"• /rep + / - (в reply)\n"
        f"• /myvip /viplist /viptop\n"
        f"• /mrp /vipnick (VIP)\n\n"
        f"📦 <b>Поиск файлов:</b>\n"
        f"• <code>!гл</code> <code>!вн</code> <code>!кр</code> <code>!лайт</code> <code>!тв</code> <code>!видео</code>\n"
    )
    if lvl >= 1:
        text += f"\n🍀 <b>Уровень 1+:</b>\n• /mods\n• /антиспам вкл/выкл\n• /автомуть вкл/выкл\n"
    if lvl >= 2:
        text += f"\n🌟 <b>Уровень 2+:</b>\n• /warn @user причина\n• /unwarn @user\n• /mute @user\n• /unmute @user\n"
    if lvl >= 3:
        text += f"\n⚡ <b>Уровень 3+:</b>\n• /бан @user\n• /разбан @user\n• /кик @user\n"
    if lvl >= 4:
        text += f"\n🔥 <b>Уровень 4+:</b>\n• /addmod @user [1-5] [Имя]\n• /delmod @user\n• /хелпер /модератор /старший\n• /clearwarns @user\n• /vip @user [дней] [уровень]\n• /unvip @user\n• /badge @user текст — выдать бейдж\n• /unbadge @user текст — снять бейдж\n"
    if lvl >= 5:
        text += f"\n💎 <b>Уровень 5+:</b>\n• /заместитель @user\n• /setrules &lt;текст&gt;\n• /setwelcome &lt;текст&gt;\n"
    if lvl >= 6:
        text += f"\n👑 <b>Уровень 6:</b> все команды\n"
    text += f"\n🎯 <b>Твой уровень модератора:</b> {RANKS.get(lvl, 'Пользователь')} (ур. {lvl})\n📊 <b>Твой XP-уровень:</b> {get_level_xp(message.from_user.id)}\n🎁 <b>Авто-VIP:</b> {AUTO_VIP_MESSAGES} сообщений = VIP на {AUTO_VIP_DAYS} дн."
    await message.answer(text, parse_mode="HTML")


# ================= XP =================
@dp.message(Command("xp", "уровень", "lvl"))
async def cmd_xp(message: Message):
    if message.chat.type == "channel":
        return
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    lvl, cur, need, pct = get_level_progress(target.id)
    xp = get_xp(target.id)
    bar = format_xp_bar(pct)
    await message.answer(
        f"📊 <b>XP и уровень</b>\n\n"
        f"👤 <b>{html.quote(target.first_name)}</b>\n\n"
        f"🎯 <b>Уровень:</b> {lvl}/{MAX_LEVEL}\n"
        f"📈 <b>XP:</b> {xp}\n"
        f"📊 <b>Прогресс:</b> {cur}/{need} ({pct}%)\n"
        f"`{bar}`\n\n"
        f"💬 <b>За сообщение:</b> +{XP_PER_MESSAGE} XP",
        parse_mode="HTML"
    )


# ================= ДОСТИЖЕНИЯ =================
@dp.message(Command("achievements", "ачивки", "достижения"))
async def cmd_achievements(message: Message):
    if message.chat.type == "channel":
        return
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    check_achievements(target.id)
    await message.answer(format_achievements(target.id), parse_mode="HTML")


# ================= БЕЙДЖИ =================
@dp.message(Command("badges", "бейджи"))
async def cmd_badges(message: Message):
    if message.chat.type == "channel":
        return
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    await message.answer(format_badges(target.id), parse_mode="HTML")


@dp.message(Command("badge", "бейдж"))
async def cmd_badge(message: Message):
    if message.chat.type == "channel":
        return
    if not can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+.")
        return
    target_id, target_name, rest = await _resolve_target(message)
    if target_id is None: return
    if not rest:
        await message.answer("⚠️ Использование: /badge @user текст бейджа")
        return
    if add_badge(target_id, rest[:50], message.from_user.id, message.from_user.first_name or "—"):
        await message.answer(f"🏅 Бейдж <b>{html.quote(rest[:50])}</b> выдан {html.quote(str(target_name))}.", parse_mode="HTML")
    else:
        await message.answer("❌ Уже есть такой бейдж.")


@dp.message(Command("unbadge", "снятьбейдж"))
async def cmd_unbadge(message: Message):
    if message.chat.type == "channel":
        return
    if not can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+.")
        return
    target_id, target_name, rest = await _resolve_target(message)
    if target_id is None: return
    if not rest:
        await message.answer("⚠️ Использование: /unbadge @user текст бейджа")
        return
    if remove_badge(target_id, rest[:50]):
        await message.answer(f"✅ Бейдж снят с {html.quote(str(target_name))}.", parse_mode="HTML")
    else:
        await message.answer("❌ Такого бейджа нет.")


# ================= ПУБЛИЧНЫЙ ПРОФИЛЬ =================
@dp.message(Command("u", "user", "юзер"))
async def cmd_public_profile(message: Message):
    if message.chat.type == "channel":
        return
    target_id = None
    target_name = None
    if message.reply_to_message:
        target = message.reply_to_message.from_user
        target_id = target.id
        target_name = target.first_name
    else:
        parts = message.text.split(maxsplit=1)
        if len(parts) < 2:
            await message.answer("⚠️ Использование: /u @username")
            return
        arg = parts[1].strip()
        if arg.startswith("@"):
            username = arg[1:].lower()
            found = find_id_by_username(username)
            if not found:
                await message.answer("⚠️ Пользователь не найден. Пусть напишет в чат.")
                return
            target_id = found
            target_name = f"@{username}"
        elif arg.isdigit():
            target_id = int(arg)
            target_name = f"ID {arg}"
        else:
            await message.answer("⚠️ Укажи @username или ID.")
            return

    prof = get_profile(target_id)
    stat = STATS.get(str(target_id), {})
    total = len(stat.get("messages", []))
    lvl_xp, cur, need, pct = get_level_progress(target_id)
    vip = get_vip(target_id)
    vip_line = ""
    if vip:
        info = get_vip_level_info(vip)
        vip_line = f"\n{info['emoji']} <b>VIP {info['name']}</b>"
    rep = prof.get("reputation", 0)
    badges = get_badges(target_id)
    badges_line = ""
    if badges:
        badges_line = "\n🏅 <b>Бейджи:</b> " + ", ".join(html.quote(b["badge"]) for b in badges)
    ach_count = len(ACHIEVEMENTS.get(str(target_id), []))

    text = (
        f"👤 <b>Публичный профиль</b>\n\n"
        f"<b>{html.quote(target_name or str(target_id))}</b>\n"
        f"🆔 <code>{target_id}</code>\n\n"
        f"📊 <b>Уровень:</b> {lvl_xp}\n"
        f"⭐ <b>Репутация:</b> {rep}\n"
        f"💬 <b>Сообщений:</b> {total}{vip_line}{badges_line}\n"
        f"🏆 <b>Достижений:</b> {ach_count}\n\n"
        f"📋 Подробнее: <code>/profile</code>"
    )
    await message.answer(text, parse_mode="HTML")


# ================= СРАВНЕНИЕ =================
@dp.message(Command("compare", "сравнить", "vs"))
async def cmd_compare(message: Message):
    if message.chat.type == "channel":
        return
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        await message.answer(
            "⚠️ Использование: <code>/compare @user1 @user2</code>\n"
            "Или: <code>/compare @user1</code> (в reply на второго)",
            parse_mode="HTML"
        )
        return

    # определяем двух пользователей
    user1_id = user2_id = None
    user1_name = user2_name = None

    if message.reply_to_message:
        # reply — один из двух
        target = message.reply_to_message.from_user
        user2_id = target.id
        user2_name = target.first_name
        arg = parts[1].strip()
        if arg.startswith("@"):
            u1 = find_id_by_username(arg[1:].lower())
            if u1:
                user1_id = u1
                user1_name = arg
        elif arg.isdigit():
            user1_id = int(arg)
            user1_name = f"ID {arg}"
    else:
        arg1 = parts[1].strip().lstrip("@").lower()
        arg2 = parts[2].strip().lstrip("@").lower()
        u1 = find_id_by_username(arg1)
        u2 = find_id_by_username(arg2)
        if u1: user1_id, user1_name = u1, f"@{arg1}"
        if u2: user2_id, user2_name = u2, f"@{arg2}"

    if not user1_id or not user2_id:
        await message.answer("⚠️ Не могу найти обоих пользователей. Пусть напишут в чат.")
        return

    def get_stats(uid):
        stat = STATS.get(str(uid), {})
        total = len(stat.get("messages", []))
        lvl, _, _, _ = get_level_progress(uid)
        rep = PROFILES.get(str(uid), {}).get("reputation", 0)
        xp = get_xp(uid)
        warns = len(WARNS.get(str(uid), []))
        ach = len(ACHIEVEMENTS.get(str(uid), []))
        return {
            "msgs": total, "lvl": lvl, "rep": rep, "xp": xp,
            "warns": warns, "ach": ach, "vip": is_vip(uid)
        }

    s1 = get_stats(user1_id)
    s2 = get_stats(user2_id)

    def cmp_line(label, v1, v2, higher_better=True):
        if v1 > v2:
            winner = "🟢 " + html.quote(user1_name or "U1")
        elif v2 > v1:
            winner = "🟢 " + html.quote(user2_name or "U2")
        else:
            winner = "🤝 Ничья"
        return f"{label}: <b>{v1}</b> vs <b>{v2}</b> → {winner}\n"

    text = f"⚔️ <b>Сравнение профилей</b>\n\n"
    text += f"👤 <b>1:</b> {html.quote(user1_name or str(user1_id))}\n"
    text += f"👤 <b>2:</b> {html.quote(user2_name or str(user2_id))}\n\n"
    text += cmp_line("💬 Сообщений", s1["msgs"], s2["msgs"])
    text += cmp_line("📊 Уровень", s1["lvl"], s2["lvl"])
    text += cmp_line("⭐ Репутация", s1["rep"], s2["rep"])
    text += cmp_line("💎 VIP", "Да" if s1["vip"] else "Нет", "Да" if s2["vip"] else "Нет")
    text += cmp_line("🏆 Достижений", s1["ach"], s2["ach"])
    text += cmp_line("📝 Варнов", s1["warns"], s2["warns"], higher_better=False)

    await message.answer(text, parse_mode="HTML")


# ================= ПРОФИЛЬ =================
@dp.message(Command("profile", "ктоя", "профиль"))
async def cmd_profile(message: Message):
    if message.chat.type == "channel":
        return
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    prof = get_profile(target.id)
    stat = STATS.get(str(target.id), {})
    msgs = stat.get("messages", [])
    now = time.time()
    total_msgs = len(msgs)
    msgs_today = sum(1 for t in msgs if now - t <= 86400)
    msgs_week = sum(1 for t in msgs if now - t <= 7 * 86400)
    msgs_month = sum(1 for t in msgs if now - t <= 30 * 86400)
    lvl = 0
    if target.id == MAIN_ADMIN: lvl = 6
    elif target.username:
        mi = get_mod_info(target.username)
        if mi: lvl = int(mi.get("level", 0))
    rank = RANKS.get(lvl, "👤 Пользователь")
    rep = prof.get("reputation", 0)
    first_seen = prof.get("first_seen", now)
    first_str = time.strftime("%d.%m.%Y %H:%M", time.localtime(first_seen))
    last_active = prof.get("last_active", now)
    diff = now - last_active
    if diff < 60: last_str = "только что"
    elif diff < 3600: last_str = f"{int(diff // 60)} мин. назад"
    elif diff < 86400: last_str = f"{int(diff // 3600)} ч. назад"
    else: last_str = f"{int(diff // 86400)} дн. назад"
    vip = get_vip(target.id)
    vip_line = ""
    if vip:
        info = get_vip_level_info(vip)
        vip_line = f"\n{info['emoji']} <b>VIP {info['name']}</b>"
    chart = build_activity_chart(target.id)
    lvl_xp, cur, need, pct = get_level_progress(target.id)
    bar = format_xp_bar(pct)

    text = (
        f"📊 <b>Профиль</b>\n\n"
        f"👤 <b>{html.quote(target.first_name)}</b>\n"
        f"📛 @{html.quote(target.username or '—')} • 🆔 <code>{target.id}</code>\n\n"
        f"🎖 <b>Статус:</b> {rank}{vip_line}\n"
        f"⭐ <b>Репутация:</b> {rep} • 💬 <b>Сообщений:</b> {total_msgs}\n"
        f"📊 <b>Уровень:</b> {lvl_xp}/{MAX_LEVEL} ({cur}/{need}) `{bar}`\n\n"
        f"📅 <b>Активность:</b>\n"
        f"🆕 Первое появление: {first_str}\n"
        f"🕐 Последний актив: {last_str}\n"
        f"📊 День: {msgs_today} • 📆 Неделя: {msgs_week} • 🗓 Месяц: {msgs_month}\n\n"
        f"📈 <b>График за 7 дней:</b>\n"
        f"<code>{chart}</code>"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📖 Описание", callback_data=f"prof_desc_{target.id}"),
         InlineKeyboardButton(text="🏆 Награды", callback_data=f"prof_rewards_{target.id}")],
        [InlineKeyboardButton(text="👥 Кружки", callback_data=f"prof_circles_{target.id}"),
         InlineKeyboardButton(text="📌 Закладки", callback_data=f"prof_bookmarks_{target.id}")],
        [InlineKeyboardButton(text="🏆 Достижения", callback_data=f"prof_ach_{target.id}"),
         InlineKeyboardButton(text="🏅 Бейджи", callback_data=f"prof_badges_{target.id}")],
    ])

    # Пытаемся получить аватарку
    try:
        photos = await bot.get_user_profile_photos(target.id, limit=1)
        if photos.total_count > 0:
            photo_id = photos.photos[0][0].file_id
            await message.answer_photo(
                photo_id,
                caption=text,
                parse_mode="HTML",
                reply_markup=kb
            )
            return
    except Exception:
        pass

    await message.answer(text, parse_mode="HTML", reply_markup=kb)


@dp.callback_query(F.data.startswith("prof_"))
async def cb_profile_buttons(callback: CallbackQuery):
    parts = callback.data.split("_")
    action = parts[1]
    target_id = int(parts[2])
    if action == "desc":
        await callback.answer()
        prof = get_profile(target_id)
        desc = prof.get("desc", "") or "<i>Описание пока не заполнено.</i>"
        await callback.message.answer(
            f"📖 <b>Описание профиля</b>\n\n"
            f"👤 <b>{html.quote(callback.from_user.first_name)}</b>\n"
            f"📝 {desc}\n\n"
            f"✏️ Заполнить: <code>/setdesc текст</code>",
            parse_mode="HTML"
        )
    elif action == "rewards":
        await callback.answer()
        rewards = get_rewards(target_id)
        text = "🏆 <b>Награды</b>\n\n"
        text += "📭 Пока нет наград. Активничай!" if not rewards else "\n".join(f"{e} {n}" for e, n in rewards)
        await callback.message.answer(text, parse_mode="HTML")
    elif action == "circles":
        await callback.answer()
        my = [name for name, c in CIRCLES.items() if target_id in c.get("members", [])]
        text = "👥 <b>Кружки</b>\n\n"
        if not my: text += "📭 Пока не состоит в кружках.\n"
        else:
            for name in my: text += f"• <b>{html.quote(name)}</b> — {len(CIRCLES[name]['members'])} участн.\n"
        text += "\n📌 Создать: /circle создать название"
        await callback.message.answer(text, parse_mode="HTML")
    elif action == "bookmarks":
        await callback.answer()
        bms = BOOKMARKS.get(str(target_id), [])
        text = "📌 <b>Закладки</b>\n\n"
        if not bms: text += "📭 Закладок пока нет.\n"
        else:
            for i, b in enumerate(bms[-10:], 1):
                t = time.strftime("%d.%m.%Y", time.localtime(b["time"]))
                text += f"{i}. {t} — {html.quote(b['text'])}\n"
        text += "\n🔖 Добавить: /bookmark текст"
        await callback.message.answer(text, parse_mode="HTML")
    elif action == "ach":
        await callback.answer()
        check_achievements(target_id)
        await callback.message.answer(format_achievements(target_id), parse_mode="HTML")
    elif action == "badges":
        await callback.answer()
        await callback.message.answer(format_badges(target_id), parse_mode="HTML")


@dp.message(Command("setdesc", "описание"))
async def cmd_setdesc(message: Message):
    if message.chat.type == "channel":
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Использование: /setdesc <текст>")
        return
    prof = get_profile(message.from_user.id)
    prof["desc"] = html.quote(parts[1].strip()[:200])
    save_profiles()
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
        await message.answer("Использование: /rep + или /rep - (в ответ на сообщение)")
        return
    prof = get_profile(target.id)
    if parts[1] == "+":
        prof["reputation"] = prof.get("reputation", 0) + 1
        save_profiles()
        await message.answer(f"✨ <b>+1 репутация</b> для {html.quote(target.first_name)}\n📊 Теперь: <b>{prof['reputation']}</b>", parse_mode="HTML")
    else:
        prof["reputation"] = prof.get("reputation", 0) - 1
        save_profiles()
        await message.answer(f"💢 <b>-1 репутация</b> для {html.quote(target.first_name)}\n📊 Теперь: <b>{prof['reputation']}</b>", parse_mode="HTML")


@dp.message(Command("rewards", "награды"))
async def cmd_rewards(message: Message):
    if message.chat.type == "channel":
        return
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    rewards = get_rewards(target.id)
    text = f"🏆 <b>Награды {html.quote(target.first_name)}</b>\n\n"
    text += "📭 Пока нет наград. Активничай!" if not rewards else "\n".join(f"{e} {n}" for e, n in rewards)
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("circle", "кружок"))
async def cmd_circle(message: Message):
    if message.chat.type == "channel":
        return
    parts = message.text.split(maxsplit=3)
    if len(parts) < 2:
        await message.answer(
            "👥 <b>Кружки</b>\n\n"
            "• <code>/circle список</code> — все кружки\n"
            "• <code>/circle создать название [описание]</code>\n"
            "• <code>/circle вступить название</code>\n"
            "• <code>/circle выйти название</code>",
            parse_mode="HTML"
        )
        return
    action = parts[1].lower()
    if action in ("список", "list"):
        if not CIRCLES:
            await message.answer("📭 Кружков пока нет.")
            return
        text = "👥 <b>Все кружки</b>\n\n"
        for name, c in CIRCLES.items(): text += f"• <b>{html.quote(name)}</b> — {len(c['members'])} участн.\n"
        await message.answer(text, parse_mode="HTML")
        return
    if action == "создать" and len(parts) > 2:
        name = parts[2].strip()
        desc = parts[3].strip() if len(parts) > 3 else ""
        if create_circle(name, message.from_user.id, desc):
            await message.answer(f"✅ Кружок <b>{html.quote(name)}</b> создан.", parse_mode="HTML")
        else:
            await message.answer("❌ Кружок с таким названием уже есть.")
        return
    if action == "вступить" and len(parts) > 2:
        name = parts[2].strip()
        if join_circle(name, message.from_user.id):
            await message.answer(f"✅ Ты вступил в кружок <b>{html.quote(name)}</b>.", parse_mode="HTML")
        else:
            await message.answer("❌ Кружок не найден.")
        return
    if action == "выйти" and len(parts) > 2:
        name = parts[2].strip()
        if leave_circle(name, message.from_user.id):
            await message.answer(f"✅ Ты вышел из кружка <b>{html.quote(name)}</b>.", parse_mode="HTML")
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
        await message.answer("🔖 <b>Закладка</b>\n\n• <code>/bookmark текст</code> — добавить\n• <code>/bookmarks</code> — список", parse_mode="HTML")
        return
    add_bookmark(message.from_user.id, parts[1].strip())
    await message.answer("✅ Закладка добавлена.")


@dp.message(Command("bookmarks", "закладки"))
async def cmd_bookmarks(message: Message):
    if message.chat.type == "channel":
        return
    bms = BOOKMARKS.get(str(message.from_user.id), [])
    if not bms:
        await message.answer("📭 Закладок пока нет.")
        return
    text = "📌 <b>Твои закладки</b>\n\n"
    for i, b in enumerate(bms[-20:], 1):
        t = time.strftime("%d.%m.%Y %H:%M", time.localtime(b["time"]))
        text += f"{i}. {t} — {html.quote(b['text'])}\n"
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("privileges", "привилегии", "perks", "vipinfo", "вип"))
async def cmd_privileges(message: Message):
    if message.chat.type == "channel":
        return
    vip = get_vip(message.from_user.id)
    if vip:
        info = get_vip_level_info(vip)
        status = f"✅ У тебя есть VIP: {info['emoji']} <b>{info['name']}</b>"
    else:
        status = "❌ У тебя нет VIP-статуса"
    text = (
        f"💎 <b>VIP-привилегии Yami Support</b>\n\n"
        f"<b>Твой статус:</b> {status}\n\n"
        f"🎁 <b>Что даёт VIP:</b>\n"
        f"• 💎 Бейдж в чате и профиле\n"
        f"• 🚫 Освобождение от фильтров (ссылки, капс, спам, 18+)\n"
        f"• 📋 Карточка /myvip\n"
        f"• 🏆 VIP-топ /viptop\n"
        f"• 📛 Титул /title\n"
        f"• 🔹 Личные РП-команды /mrp\n"
        f"• ✨ Значок в нике /vipnick\n"
        f"• ⚡ Приоритет в вопросах\n\n"
        f"🏆 <b>Уровни VIP:</b>\n"
        f"🥉 Бронза\n🥈 Серебро\n🥇 Золото\n💎 Алмаз\n👑 Легенда\n\n"
        f"🎁 <b>Авто-VIP:</b> за <b>{AUTO_VIP_MESSAGES}</b> сообщений\n"
        f"→ VIP Золото на <b>{AUTO_VIP_DAYS} дн.</b>\n\n"
        f"👮 <b>Выдают:</b> уровень 4+\n"
        f"📌 <b>Команда:</b> <code>/vip @user [дней] [уровень]</code>"
    )
    await message.answer(text, parse_mode="HTML")


# ================= VIP =================
@dp.message(Command("vip"))
async def cmd_vip(message: Message):
    if message.chat.type == "channel":
        return
    if not can_vip(message.from_user):
        await message.answer("❌ Только уровень 4+ может выдавать VIP.")
        return
    parts = message.text.split(maxsplit=2)
    target_id = target_name = days_arg = level_arg = None
    if message.reply_to_message:
        target = message.reply_to_message.from_user
        target_id = target.id
        target_name = target.first_name or target.username or f"ID {target_id}"
        if len(parts) > 1: days_arg = parts[1].strip()
        if len(parts) > 2: level_arg = parts[2].strip()
    else:
        if len(parts) < 2:
            await message.answer(
                "⚠️ Использование: <code>/vip @username [дней] [уровень]</code>\n"
                "Пример: <code>/vip @user 30 gold</code>\n"
                "Уровни: bronze, silver, gold, diamond, legend\n"
                "Или ответь на сообщение: <code>/vip 30</code>",
                parse_mode="HTML"
            )
            return
        arg = parts[1].strip()
        if arg.isdigit():
            target_id = int(arg)
            target_name = f"ID {arg}"
        elif arg.startswith("@"):
            username = arg[1:].lower()
            found = find_id_by_username(username)
            if not found:
                await message.answer("⚠️ Пользователь не найден. Пусть напишет в чат.")
                return
            target_id = found
            target_name = f"@{username}"
        else:
            await message.answer("⚠️ Укажи @username или ответь на сообщение.")
            return
        if len(parts) > 2: days_arg = parts[2].strip()
    days = 30
    if days_arg and days_arg.isdigit():
        days = int(days_arg)
    days = max(1, min(days, 3650))
    level = DEFAULT_VIP
    if level_arg and level_arg.lower() in VIP_LEVELS:
        level = level_arg.lower()
    name = target_name or f"ID {target_id}"
    add_vip(target_id, level, name, days, message.from_user.id, message.from_user.first_name or "—")
    info = VIP_LEVELS.get(level, VIP_LEVELS[DEFAULT_VIP])
    await message.answer(
        f"💎 <b>VIP выдан</b>\n\n"
        f"👤 <b>{html.quote(str(name))}</b>\n"
        f"{info['emoji']} {info['name']}\n"
        f"📅 Срок: <b>{days} дн.</b>\n"
        f"👮 Выдал: {html.quote(message.from_user.first_name or '—')}\n\n"
        f"📋 Карточка: <code>/myvip</code>",
        parse_mode="HTML"
    )


@dp.message(Command("unvip", "снятьвип"))
async def cmd_unvip(message: Message):
    if message.chat.type == "channel":
        return
    if not can_vip(message.from_user):
        await message.answer("❌ Только уровень 4+ может снимать VIP.")
        return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None: return
    if remove_vip(target_id):
        await message.answer(f"✅ VIP снят с {html.quote(str(target_name))}.", parse_mode="HTML")
    else:
        await message.answer(f"❌ У {html.quote(str(target_name))} нет VIP.", parse_mode="HTML")


@dp.message(Command("myvip", "мойвип"))
async def cmd_myvip(message: Message):
    if message.chat.type == "channel":
        return
    vip = get_vip(message.from_user.id)
    if not vip:
        await message.answer(
            f"💎 <b>У тебя нет VIP-статуса</b>\n\n"
            f"VIP выдаётся администрацией за активность.\n"
            f"🎁 Или автоматически за <b>{AUTO_VIP_MESSAGES}</b> сообщений!",
            parse_mode="HTML"
        )
        return
    card = format_vip_card(message.from_user.id, username=message.from_user.username or "", first_name=message.from_user.first_name or "")
    await message.answer(card, parse_mode="HTML")


@dp.message(Command("viplist", "списоквип", "випы"))
async def cmd_viplist(message: Message):
    if message.chat.type == "channel":
        return
    if not VIP:
        await message.answer("💎 <b>VIP-пользователей пока нет.</b>", parse_mode="HTML")
        return
    text = "💎 <b>VIP-пользователи Yami Support</b>\n\n"
    active = 0
    for uid, vip in sorted(VIP.items(), key=lambda x: x[1].get("expires", 0)):
        info = get_vip_level_info(vip)
        if not info: continue
        active += 1
        name = vip.get("name", f"ID {uid}")
        expires = vip.get("expires", 0)
        left_str = f"⏳ {max(0, int((expires - time.time()) / 86400))} дн." if expires else "♾ Навсегда"
        text += f"{info['emoji']} <b>{html.quote(name)}</b> — {left_str}\n"
    if active == 0:
        await message.answer("💎 <b>Активных VIP нет.</b>", parse_mode="HTML")
        return
    text += f"\n👥 Всего VIP: <b>{active}</b>"
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("vipnick", "випник"))
async def cmd_vipnick(message: Message):
    if message.chat.type == "channel":
        return
    if not is_vip(message.from_user.id):
        await message.answer("❌ Только для VIP-пользователей.")
        return
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer(
            "💎 <b>Значок в нике</b>\n\n"
            "• <code>/vipnick start</code> — 💎 в начало\n"
            "• <code>/vipnick end</code> — 💎 в конец\n"
            "• <code>/vipnick off</code> — убрать",
            parse_mode="HTML"
        )
        return
    arg = parts[1].lower()
    if arg not in ("start", "end", "off"):
        await message.answer("Использование: /vipnick start | end | off")
        return
    set_nick_emoji(message.from_user.id, arg)
    await message.answer(f"✅ Значок в нике: <b>{arg}</b>", parse_mode="HTML")


@dp.message(Command("mrp"))
async def cmd_mrp(message: Message):
    if message.chat.type == "channel":
        return
    if not is_vip(message.from_user.id):
        await message.answer("❌ Только для VIP-пользователей.")
        return
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        my = [(k, v) for k, v in MRP.items() if v.get("owner") == message.from_user.id]
        if not my:
            await message.answer("📭 <b>У тебя нет личных РП-команд.</b>\n\nСоздай: <code>/mrp создать название текст</code>", parse_mode="HTML")
            return
        text = "📋 <b>Твои РП-команды:</b>\n\n"
        for name, info in my: text += f"• <code>{html.quote(name)}</code> — {html.quote(info.get('text', '—'))}\n"
        await message.answer(text, parse_mode="HTML")
        return
    action = parts[1].lower()
    if action == "создать" and len(parts) > 2:
        rest = parts[2].split(maxsplit=1)
        if len(rest) < 2:
            await message.answer("Использование: /mrp создать <название> <текст>")
            return
        name = rest[0].lower()[:20]
        txt = rest[1][:100]
        MRP[name] = {"owner": message.from_user.id, "text": txt}
        save_mrp()
        await message.answer(f"✅ РП-команда <code>{html.quote(name)}</code> создана.", parse_mode="HTML")
        return
    if action == "удалить" and len(parts) > 2:
        name = parts[2].strip().lower()
        if name in MRP and MRP[name]["owner"] == message.from_user.id:
            MRP.pop(name)
            save_mrp()
            await message.answer(f"✅ РП-команда <code>{html.quote(name)}</code> удалена.", parse_mode="HTML")
        else:
            await message.answer("❌ Такой РП-команды нет.")
        return
    await message.answer(
        "📖 <b>МРП-команды</b>\n\n"
        "• <code>/mrp</code> — список\n"
        "• <code>/mrp создать название текст</code>\n"
        "• <code>/mrp удалить название</code>",
        parse_mode="HTML"
    )


@dp.message(Command("title", "титул"))
async def cmd_title(message: Message):
    if message.chat.type == "channel":
        return
    if not is_vip(message.from_user.id):
        await message.answer("❌ Только для VIP-пользователей.")
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("📛 Использование: /title Твой титул")
        return
    title = parts[1].strip()[:32]
    vip = get_vip(message.from_user.id)
    if vip:
        vip["title"] = title
        VIP[str(message.from_user.id)] = vip
        save_vip()
        await message.answer(f"✅ Титул установлен: <b>{html.quote(title)}</b>", parse_mode="HTML")


@dp.message(Command("viroll", "випроул"))
async def cmd_viroll(message: Message):
    if message.chat.type == "channel":
        return
    if not is_mod(message.from_user):
        await message.answer("❌ Только для модераторов.")
        return
    if not VIP:
        await message.answer("💎 Нет VIP-пользователей для розыгрыша.")
        return
    active = [(uid, v) for uid, v in VIP.items() if not v.get("expires") or v["expires"] > time.time()]
    if not active:
        await message.answer("💎 Нет активных VIP.")
        return
    winner_uid, winner = random.choice(active)
    name = winner.get("name", f"ID {winner_uid}")
    info = get_vip_level_info(winner)
    await message.answer(
        f"🎲 <b>VIP-Розыгрыш!</b>\n\n"
        f"🎉 Победитель: <b>{html.quote(name)}</b>\n"
        f"{info['emoji']} {info['name']}\n\n✨ Поздравляем!",
        parse_mode="HTML"
    )


# ================= ВОПРОСЫ / ПРЕДЛОЖЕНИЯ =================
@dp.message(Command("вопросы", "вопрос"))
async def cmd_questions(message: Message):
    if message.chat.type == "channel":
        return
    if not QUESTIONS:
        await message.answer("📭 <b>Вопросов пока нет.</b>\n\nЗадай свой вопрос в личке боту: @YamiSupportBot", parse_mode="HTML")
        return
    text = "📋 <b>Последние вопросы:</b>\n\n"
    for q in QUESTIONS[-10:]:
        username = f"@{html.quote(q['username'])}" if q.get("username") else "без @"
        vip_mark = " 💎" if is_vip(q.get("id", 0)) else ""
        text += f"👤 <b>{html.quote(q['name'])}</b>{vip_mark} ({username})\n💬 {html.quote(q['text'])}\n\n"
    await message.answer(text, parse_mode="HTML")


async def handle_suggestion(message: Message, text: str):
    SUGGESTIONS.append({"id": message.from_user.id, "name": message.from_user.first_name, "username": message.from_user.username, "text": text})
    vip_mark = " 💎 VIP" if is_vip(message.from_user.id) else ""
    try:
        await bot.send_message(
            MAIN_ADMIN,
            f"💡 <b>Предложение</b>{vip_mark}\n\n"
            f"👤 {html.quote(message.from_user.first_name)} (@{html.quote(message.from_user.username or '')})\n\n"
            f"{html.quote(text)}",
            reply_markup=reply_kb(message.from_user.id),
            parse_mode="HTML"
        )
    except Exception: pass
    await message.answer("✅ <b>Спасибо!</b>\n\nПредложение отправлено администрации.", parse_mode="HTML")


@dp.message(Command("предложение", "идея"))
async def cmd_suggestion(message: Message):
    if message.chat.type == "channel":
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        pending_suggestion.add(message.from_user.id)
        await message.answer("💡 <b>Отправь своё предложение</b>\n\nНапиши его следующим сообщением:", parse_mode="HTML")
        return
    await handle_suggestion(message, parts[1].strip())


@dp.message(Command("предложения", "идеи"))
async def cmd_suggestions(message: Message):
    if message.chat.type == "channel":
        return
    if not SUGGESTIONS:
        await message.answer("📭 <b>Предложений пока нет.</b>\n\nОтправь своё: /предложение &lt;текст&gt;", parse_mode="HTML")
        return
    text = "💡 <b>Последние предложения:</b>\n\n"
    for s in SUGGESTIONS[-10:]:
        username = f"@{html.quote(s['username'])}" if s.get("username") else "без @"
        vip_mark = " 💎" if is_vip(s.get("id", 0)) else ""
        text += f"👤 <b>{html.quote(s['name'])}</b>{vip_mark} ({username})\n💬 {html.quote(s['text'])}\n\n"
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("модераторы", "модеры", "moders"))
async def cmd_moderators(message: Message):
    if message.chat.type == "channel":
        return
    if not DATA["mods"]:
        await message.answer("👮 <b>Модераторов пока нет.</b>", parse_mode="HTML")
        return
    text = "👮 <b>Команда модераторов</b>\n\n"
    sorted_mods = sorted(DATA["mods"].items(), key=lambda x: int(x[1].get("level", 0)), reverse=True)
    for u, info in sorted_mods:
        name = info.get("name", "")
        lvl = info.get("level", 0)
        rank = RANKS.get(lvl, "—")
        vip_mark = " 💎" if u.lower() in USER_CACHE and is_vip(USER_CACHE[u.lower()]) else ""
        if name: text += f"{rank}{vip_mark}\n   <b>{html.quote(name)}</b> — @{html.quote(u)}\n"
        else: text += f"{rank}{vip_mark}\n   @{html.quote(u)}\n"
    await message.answer(text, parse_mode="HTML")


# ================= АДМИНЫ =================
async def assign_rank(message: Message, level: int):
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        await message.answer("⚠️ Укажи @username. Пример: /команда @hpaxe")
        return
    username = parts[1].strip().lstrip("@").lower()
    name = parts[2].strip() if len(parts) > 2 else ""
    if not username or username in ("модератор", "хелпер", "старший", "заместитель", "moder", "helper", "star", "zam"):
        await message.answer("⚠️ Укажи корректный @username. Пример: /модератор @hpaxe")
        return
    if level > 5:
        await message.answer("❌ Максимальный уровень — 5.")
        return
    if get_level(message.from_user) <= level:
        await message.answer("❌ Нельзя назначить уровень выше или равный своему.")
        return
    DATA["mods"][username] = {"level": level, "name": name}
    save_data()
    rank = RANKS.get(level, "—")
    display = f"{html.quote(name)} (@{html.quote(username)})" if name else f"@{html.quote(username)}"
    await message.answer(f"✅ {display} — {rank} (уровень {level}).", parse_mode="HTML")


@dp.message(Command("addmod", "добавить"))
async def cmd_addmod(message: Message):
    if message.chat.type == "channel":
        return
    if not can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+ может добавлять админов/модеров.")
        return
    parts = message.text.split(maxsplit=3)
    if len(parts) < 2:
        await message.answer("Использование: /addmod @username [уровень 1-5] [Имя]")
        return
    username = parts[1].strip().lstrip("@").lower()
    level = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 1
    name = parts[3].strip() if len(parts) > 3 else ""
    if not username or username in ("addmod", "добавить", "модератор", "хелпер", "старший", "заместитель"):
        await message.answer("⚠️ Укажи корректный @username.")
        return
    if level > 5:
        await message.answer("❌ Максимальный уровень — 5.")
        return
    if get_level(message.from_user) <= level:
        await message.answer("❌ Нельзя назначить уровень выше или равный своему.")
        return
    DATA["mods"][username] = {"level": level, "name": name}
    save_data()
    rank = RANKS.get(level, "—")
    display = f"{html.quote(name)} (@{html.quote(username)})" if name else f"@{html.quote(username)}"
    await message.answer(f"✅ {display} — {rank} (уровень {level}).", parse_mode="HTML")


@dp.message(Command("заместитель", "zam"))
async def cmd_set_zam(message: Message):
    if message.chat.type == "channel":
        return
    if not can_add_mods(message.from_user): await message.answer("❌ Только уровень 4+."); return
    if get_level(message.from_user) <= 5: await message.answer("❌ Только владелец (6 ур.) может назначить заместителя."); return
    await assign_rank(message, 5)


@dp.message(Command("старший", "star"))
async def cmd_set_star(message: Message):
    if message.chat.type == "channel":
        return
    if not can_add_mods(message.from_user): await message.answer("❌ Только уровень 4+."); return
    if get_level(message.from_user) <= 4: await message.answer("❌ Нельзя назначить уровень выше или равный своему."); return
    await assign_rank(message, 4)


@dp.message(Command("модератор", "moder"))
async def cmd_set_moder(message: Message):
    if message.chat.type == "channel":
        return
    if not can_add_mods(message.from_user): await message.answer("❌ Только уровень 4+."); return
    if get_level(message.from_user) <= 3: await message.answer("❌ Нельзя назначить уровень выше или равный своему."); return
    await assign_rank(message, 3)


@dp.message(Command("хелпер", "helper"))
async def cmd_set_helper(message: Message):
    if message.chat.type == "channel":
        return
    if not can_add_mods(message.from_user): await message.answer("❌ Только уровень 4+."); return
    if get_level(message.from_user) <= 2: await message.answer("❌ Нельзя назначить уровень выше или равный своему."); return
    await assign_rank(message, 2)


@dp.message(Command("delmod", "удалить"))
async def cmd_delmod(message: Message):
    if message.chat.type == "channel":
        return
    if not can_add_mods(message.from_user): await message.answer("❌ Только уровень 4+."); return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2: await message.answer("Использование: /delmod @username"); return
    username = parts[1].strip().lstrip("@").lower()
    if not get_mod_info(username): await message.answer("Такого админа нет."); return
    info = get_mod_info(username)
    target_lvl = int(info.get("level", 0))
    if get_level(message.from_user) <= target_lvl: await message.answer("❌ Нельзя удалить админа выше или равного по уровню."); return
    for u in list(DATA["mods"].keys()):
        if u.lower() == username: del DATA["mods"][u]; break
    save_data()
    await message.answer(f"✅ @{html.quote(username)} удалён из админов.", parse_mode="HTML")


@dp.message(Command("mods", "админы"))
async def cmd_mods(message: Message):
    if message.chat.type == "channel":
        return
    if not is_mod(message.from_user): await message.answer("❌ Только для модераторов."); return
    if not DATA["mods"]: await message.answer("👮 Админов/модеров пока нет."); return
    text = "👮 <b>Список админов/модеров:</b>\n\n"
    sorted_mods = sorted(DATA["mods"].items(), key=lambda x: int(x[1].get("level", 0)), reverse=True)
    for u, info in sorted_mods:
        name = info.get("name", "")
        lvl = info.get("level", 0)
        rank = RANKS.get(lvl, "—")
        text += f"• <b>{html.quote(name)}</b> (@{html.quote(u)}) — {rank}\n" if name else f"• @{html.quote(u)} — {rank}\n"
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("setrules", "задатьправила"))
async def cmd_setrules(message: Message):
    if message.chat.type == "channel":
        return
    if not can_edit_content(message.from_user): await message.answer("❌ Только уровень 5+."); return
    new_rules = message.text.split(maxsplit=1)
    if len(new_rules) < 2: await message.answer("Использование: /setrules <текст>"); return
    DATA["rules"] = html.quote(new_rules[1])
    save_data()
    await message.answer("✅ Правила обновлены.")


@dp.message(Command("setwelcome", "задатьприветствие"))
async def cmd_setwelcome(message: Message):
    if message.chat.type == "channel":
        return
    if not can_edit_content(message.from_user): await message.answer("❌ Только уровень 5+."); return
    new_welcome = message.text.split(maxsplit=1)
    if len(new_welcome) < 2: await message.answer("Использование: /setwelcome <текст>"); return
    DATA["welcome"] = html.quote(new_welcome[1])
    save_data()
    await message.answer("✅ Приветствие обновлено.")


# ================= ВАРНЫ / МУТ / БАН =================
async def _resolve_target(message: Message, allow_self: bool = False):
    if message.reply_to_message:
        target = message.reply_to_message.from_user
        parts = message.text.split(maxsplit=1)
        reason = parts[1].strip() if len(parts) > 1 else None
        return target.id, target.username or target.first_name, reason
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        if allow_self: return message.from_user.id, message.from_user.username or message.from_user.first_name, None
        await message.answer("⚠️ Ответь на сообщение, укажи @username или ID.\nПример: <code>/warn @user причина</code>", parse_mode="HTML")
        return None, None, None
    arg = parts[1].strip()
    reason = parts[2].strip() if len(parts) > 2 else None
    if arg.isdigit(): return int(arg), f"ID {arg}", reason
    if arg.startswith("@"):
        username = arg[1:].lower()
        found = find_id_by_username(username)
        if found: return found, f"@{username}", reason
        await message.answer("⚠️ Пользователь не найден. Пусть напишет в чат или используй reply.")
        return None, None, None
    await message.answer("⚠️ Укажи @username или ID, либо ответь на сообщение.")
    return None, None, None


@dp.message(Command("warn", "варн"))
async def cmd_warn(message: Message):
    if message.chat.type == "channel":
        return
    if not can_mute(message.from_user): await message.answer("❌ Недостаточно прав (нужен уровень 2+)."); return
    target_id, target_name, reason = await _resolve_target(message)
    if target_id is None: return
    if not reason: reason = "Не указана"
    count = add_warn(target_id, reason, message.from_user.id, message.from_user.first_name or "—")
    await message.answer(
        f"⚠️ <b>Варн выдан</b>\n\n"
        f"👤 {html.quote(str(target_name))}\n"
        f"📝 Причина: {html.quote(reason)}\n"
        f"📌 Всего варнов: <b>{count}</b>\n"
        f"⏳ Автоснятие через {WARN_AUTO_REMOVE_DAYS} дн.",
        parse_mode="HTML"
    )


@dp.message(Command("unwarn", "снятьварн", "унварн"))
async def cmd_unwarn(message: Message):
    if message.chat.type == "channel":
        return
    if not can_mute(message.from_user): await message.answer("❌ Недостаточно прав (нужен уровень 2+)."); return
    target_id, target_name, reason = await _resolve_target(message)
    if target_id is None: return
    if not remove_last_warn(target_id):
        await message.answer(f"❌ У {html.quote(str(target_name))} нет варнов.", parse_mode="HTML")
        return
    left = len(get_user_warns(target_id))
    text = f"✅ <b>Варн снят</b>\n\n👤 {html.quote(str(target_name))}\n"
    if reason: text += f"📝 Причина: {html.quote(reason)}\n"
    text += f"📌 Осталось варнов: <b>{left}</b>"
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("clearwarns", "очиститьварны"))
async def cmd_clearwarns(message: Message):
    if message.chat.type == "channel":
        return
    if not can_add_mods(message.from_user): await message.answer("❌ Только уровень 4+."); return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None: return
    if clear_all_warns(target_id): await message.answer(f"✅ Все варны с {html.quote(str(target_name))} сняты.", parse_mode="HTML")
    else: await message.answer(f"❌ У {html.quote(str(target_name))} нет варнов.", parse_mode="HTML")


@dp.message(Command("warns", "варны", "варнлист", "warnlist"))
async def cmd_warns_list(message: Message):
    if message.chat.type == "channel":
        return
    target_id, target_name, _ = await _resolve_target(message, allow_self=True)
    if target_id is None: return
    warns = get_user_warns(target_id)
    if not warns:
        await message.answer(f"✅ У {html.quote(str(target_name))} нет варнов.", parse_mode="HTML")
        return
    text = f"📋 <b>Варны {html.quote(str(target_name))}:</b>\n\n"
    for i, w in enumerate(warns, 1):
        t = time.strftime("%d.%m.%Y %H:%M", time.localtime(w["time"]))
        mod_name = w.get("mod_name") or f"ID {w.get('mod', '—')}"
        text += f"<b>{i}.</b> {t}\n   📝 {html.quote(w.get('reason', '—'))}\n   👮 Модератор: {html.quote(str(mod_name))}\n\n"
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("mute", "мут"))
async def cmd_mute(message: Message):
    if message.chat.type == "channel":
        return
    if not can_mute(message.from_user): await message.answer("❌ Недостаточно прав."); return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None: return
    if await mute_user(message.chat.id, target_id, MUTE_SECONDS):
        await message.answer(f"🔇 {html.quote(str(target_name))} замучен на 24 часа.", parse_mode="HTML")
    else: await message.answer("❌ Не удалось замутить.")


@dp.message(Command("unmute", "размут"))
async def cmd_unmute(message: Message):
    if message.chat.type == "channel":
        return
    if not can_mute(message.from_user): await message.answer("❌ Недостаточно прав."); return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None: return
    if await unmute_user(message.chat.id, target_id):
        await message.answer(f"🔊 {html.quote(str(target_name))} размучен.", parse_mode="HTML")
    else: await message.answer("❌ Не удалось размутить.")


@dp.message(Command("бан", "ban"))
async def cmd_ban(message: Message):
    if message.chat.type == "channel":
        return
    if not can_ban(message.from_user): await message.answer("❌ Недостаточно прав (нужен уровень 3+)."); return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None: return
    try:
        await bot.ban_chat_member(message.chat.id, target_id)
        await message.answer(f"🚫 {html.quote(str(target_name))} забанен.", parse_mode="HTML")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@dp.message(Command("разбан", "unban"))
async def cmd_unban(message: Message):
    if message.chat.type == "channel":
        return
    if not can_ban(message.from_user): await message.answer("❌ Недостаточно прав (нужен уровень 3+)."); return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None: return
    try:
        await bot.unban_chat_member(message.chat.id, target_id)
        await message.answer(f"✅ {html.quote(str(target_name))} разбанен.", parse_mode="HTML")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@dp.message(Command("кик", "kick"))
async def cmd_kick(message: Message):
    if message.chat.type == "channel":
        return
    if not can_ban(message.from_user): await message.answer("❌ Недостаточно прав (нужен уровень 3+)."); return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None: return
    try:
        await bot.ban_chat_member(message.chat.id, target_id)
        await bot.unban_chat_member(message.chat.id, target_id)
        await message.answer(f"👢 {html.quote(str(target_name))} кикнут.", parse_mode="HTML")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


# ================= CALLBACKS =================
@dp.callback_query(F.data.startswith("reply_"))
async def cb_reply(callback: CallbackQuery):
    if not is_mod(callback.from_user): await callback.answer("Только для администраторов.", show_alert=True); return
    user_id = int(callback.data.split("_")[1])
    pending_reply[callback.from_user.id] = user_id
    await callback.message.answer(f"✍️ Напиши ответ для пользователя <code>{user_id}</code> (следующим сообщением):", parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data == "suggest")
async def cb_suggest(callback: CallbackQuery):
    pending_suggestion.add(callback.from_user.id)
    await callback.message.answer("💡 <b>Предложение</b>\n\nНапиши своё предложение следующим сообщением:", parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data == "settings")
async def cb_settings(callback: CallbackQuery):
    if not is_mod(callback.from_user): await callback.answer("Только для модераторов.", show_alert=True); return
    await callback.message.edit_reply_markup(reply_markup=settings_menu())
    await callback.answer()


@dp.callback_query(F.data == "vip_menu")
async def cb_vip_menu(callback: CallbackQuery):
    await callback.message.edit_reply_markup(reply_markup=vip_menu())
    await callback.answer()


@dp.callback_query(F.data == "vip_my")
async def cb_vip_my(callback: CallbackQuery):
    await callback.answer()
    vip = get_vip(callback.from_user.id)
    if not vip:
        await callback.message.answer("💎 <b>У тебя нет VIP-статуса</b>\n\nVIP выдаётся администрацией за активность.", parse_mode="HTML")
        return
    card = format_vip_card(callback.from_user.id, username=callback.from_user.username or "", first_name=callback.from_user.first_name or "")
    await callback.message.answer(card, parse_mode="HTML")


@dp.callback_query(F.data == "vip_list")
async def cb_vip_list(callback: CallbackQuery):
    await callback.answer()
    await cmd_viplist(callback.message)


@dp.callback_query(F.data == "vip_top")
async def cb_vip_top(callback: CallbackQuery):
    await callback.answer()
    await cmd_viptop(callback.message)


@dp.callback_query(F.data == "vip_info")
async def cb_vip_info(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer(
        f"💎 <b>О VIP-статусе</b>\n\n"
        f"VIP выдаётся администрацией за активность и поддержку чата.\n\n"
        f"📌 <b>Что даёт VIP:</b>\n"
        f"• Карточка /myvip\n"
        f"• VIP-бейдж 💎 в чате\n"
        f"• Освобождение от фильтров\n"
        f"• VIP-топ /viptop\n"
        f"• Титул /title\n"
        f"• РП-команды /mrp\n"
        f"• Значок в нике /vipnick\n"
        f"• Приоритет в вопросах\n\n"
        f"🎁 <b>Авто-VIP:</b> за {AUTO_VIP_MESSAGES} сообщений\n"
        f"→ VIP {VIP_LEVELS[AUTO_VIP_LEVEL]['name']} на {AUTO_VIP_DAYS} дн.\n\n"
        f"👮 Выдают: уровень 4+",
        parse_mode="HTML"
    )


@dp.callback_query(F.data == "toggle_antispam")
async def cb_toggle_antispam(callback: CallbackQuery):
    global ANTISPAM_ENABLED
    if not is_mod(callback.from_user): await callback.answer("Только для модераторов.", show_alert=True); return
    ANTISPAM_ENABLED = not ANTISPAM_ENABLED
    DATA["antispam"] = ANTISPAM_ENABLED
    save_data()
    await callback.message.edit_reply_markup(reply_markup=settings_menu())
    await callback.answer(f"Антиспам: {'ВКЛ' if ANTISPAM_ENABLED else 'ВЫКЛ'}")


@dp.callback_query(F.data == "toggle_link")
async def cb_toggle_link(callback: CallbackQuery):
    global LINK_FILTER_ENABLED
    if not is_mod(callback.from_user): await callback.answer("Только для модераторов.", show_alert=True); return
    LINK_FILTER_ENABLED = not LINK_FILTER_ENABLED
    await callback.message.edit_reply_markup(reply_markup=settings_menu())
    await callback.answer(f"Фильтр ссылок: {'ВКЛ' if LINK_FILTER_ENABLED else 'ВЫКЛ'}")


@dp.callback_query(F.data == "back_menu")
async def cb_back_menu(callback: CallbackQuery):
    await callback.message.edit_reply_markup(reply_markup=main_menu())
    await callback.answer()


@dp.callback_query(F.data == "versions_menu")
async def cb_versions_menu(callback: CallbackQuery):
    await callback.message.edit_reply_markup(reply_markup=versions_menu())
    await callback.answer()


@dp.callback_query(F.data == "kr_obb")
async def cb_kr_obb(callback: CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📥 KR 32 OBB", url=FILES["KR"]["32 OBB"]),
         InlineKeyboardButton(text="📥 KR 64 OBB", url=FILES["KR"]["64 OBB"])],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="versions_menu")],
    ])
    await callback.message.edit_reply_markup(reply_markup=kb)
    await callback.answer()


@dp.chat_member()
async def on_new_member(event: ChatMemberUpdated):
    if event.chat.type == "channel":
        return
    if event.new_chat_member.status == ChatMemberStatus.MEMBER:
        user = event.new_chat_member.user
        welcome = DATA["welcome"].replace("{name}", html.quote(user.first_name))
        try:
            await event.answer(welcome + "\n\n" + DATA["rules"], parse_mode="HTML")
        except Exception:
            pass


# ================= ОСНОВНОЙ ОБРАБОТЧИК =================
@dp.message(F.text)
async def handle_text(message: Message):
    if message.from_user and message.from_user.is_bot:
        return
    if message.chat.type == "channel":
        return
    if message.text.lower().startswith(("/start", "/help", "/помощь")):
        return
    if message.text.startswith("/"):
        allowed = [
            "/versions", "/версии", "/video", "/видео", "/contacts", "/контакты",
            "/faq", "/частые", "/rules", "/правила", "/info", "/инфо", "/ping", "/пинг",
            "/команды", "/commands", "/cmd", "/вопросы", "/вопрос", "/предложения", "/идеи",
            "/модераторы", "/модеры", "/moders", "/addmod", "/добавить",
            "/заместитель", "/zam", "/старший", "/star", "/модератор", "/moder",
            "/хелпер", "/helper", "/delmod", "/удалить", "/mods", "/админы",
            "/setrules", "/задатьправила", "/setwelcome", "/задатьприветствие",
            "/mute", "/мут", "/unmute", "/размут", "/бан", "/ban", "/разбан", "/unban",
            "/кик", "/kick", "/предложение", "/идея", "/топ", "/top",
            "/автомуть", "/automute", "/антиспам", "/antispam",
            "/warn", "/варн", "/unwarn", "/снятьварн", "/унварн",
            "/clearwarns", "/очиститьварны", "/warns", "/варны", "/варнлист", "/warnlist",
            "/vip", "/unvip", "/снятьвип", "/viplist", "/списоквип", "/випы",
            "/myvip", "/мойвип", "/viptop", "/виптоп", "/title", "/титул",
            "/viroll", "/випроул", "/vipnick", "/випник", "/mrp",
            "/profile", "/ктоя", "/профиль", "/setdesc", "/описание",
            "/rep", "/репутация", "/rewards", "/награды", "/circle", "/кружок",
            "/bookmark", "/закладка", "/bookmarks", "/закладки",
            "/privileges", "/привилегии", "/perks", "/vipinfo", "/вип",
            "/xp", "/уровень", "/lvl",
            "/achievements", "/ачивки", "/достижения",
            "/badges", "/бейджи", "/badge", "/бейдж", "/unbadge", "/снятьбейдж",
            "/u", "/user", "/юзер", "/compare", "/сравнить", "/vs"
        ]
        if not any(message.text.lower().startswith(cmd) for cmd in allowed):
            return

    user_id = message.from_user.id
    if message.chat.type != "private" and message.from_user.username:
        USER_CACHE[message.from_user.username.lower()] = message.from_user.id

    if message.chat.type == "private":
        not_subbed = await check_subscriptions(user_id)
        if not_subbed:
            await message.answer(
                "🔒 <b>Для доступа нужно подписаться на каналы:</b>",
                reply_markup=sub_keyboard(not_subbed),
                parse_mode="HTML"
            )
            return

    if message.chat.type != "private":
        if await handle_spam(message): return

    if message.chat.type != "private" and LINK_FILTER_ENABLED and not is_mod(message.from_user) and not is_vip(user_id):
        text_to_check = (message.text or "") + " " + (message.caption or "")
        if has_link(text_to_check):
            try: await message.delete()
            except Exception: pass
            ok = await mute_user(message.chat.id, user_id, LINK_MUTE_SECONDS)
            if ok:
                await message.answer(f"🚫 {html.quote(message.from_user.first_name)} замучен на 24 часа за ссылку.\nСообщение удалено.", parse_mode="HTML")
            else:
                await message.answer(f"⚠️ {html.quote(message.from_user.first_name)}, ссылки запрещены!", parse_mode="HTML")
            return

    if message.chat.type != "private" and not is_mod(message.from_user) and not is_vip(user_id):
        if is_caps(message.text or ""):
            try: await message.delete()
            except Exception: pass
            await message.answer(f"⚠️ {html.quote(message.from_user.first_name)}, не пиши КАПСОМ!", parse_mode="HTML")
            return

    if message.chat.type != "private" and AUTO_MUTE_18 and not is_mod(message.from_user) and not is_vip(user_id):
        caption = (message.caption or "").lower()
        if message.animation or message.video or message.photo or message.sticker:
            if is_bad_content(caption):
                if await mute_user_24h(message.chat.id, user_id):
                    await message.answer(f"🚫 {html.quote(message.from_user.first_name)} замучен на 24 часа за 18+ контент.", parse_mode="HTML")
                return
        if is_bad_content(message.text):
            if await mute_user_24h(message.chat.id, user_id):
                await message.answer(f"🚫 {html.quote(message.from_user.first_name)} замучен на 24 часа за 18+ контент.", parse_mode="HTML")
            return

    if user_id in pending_suggestion:
        pending_suggestion.discard(user_id)
        await handle_suggestion(message, message.text)
        return

    if user_id in pending_reply and is_mod(message.from_user):
        target_id = pending_reply.pop(user_id)
        try:
            await bot.send_message(target_id, f"💬 <b>Ответ администрации:</b>\n\n{html.quote(message.text)}", parse_mode="HTML")
            await message.answer(f"✅ Ответ отправлен пользователю <code>{target_id}</code>.", parse_mode="HTML")
        except Exception as e:
            await message.answer(f"❌ Не удалось отправить: {e}")
        return

    if message.chat.type != "private":
        new_ach = record_message(message.from_user)
        await check_auto_vip(message.from_user, message.chat.id)
        # Уведомление о новых достижениях
        if new_ach:
            for code in new_ach:
                info = ACHIEVEMENT_LIST.get(code)
                if info:
                    try:
                        await message.answer(
                            f"🎉 <b>Новое достижение!</b>\n\n"
                            f"{info['emoji']} <b>{info['name']}</b>\n"
                            f"📝 {info['desc']}",
                            parse_mode="HTML"
                        )
                    except Exception: pass
        if not (message.text.startswith("!") or message.text.startswith("/") or message.reply_to_message):
            return

    now = time.time()
    if user_id in last_msg and now - last_msg[user_id] < COOLDOWN:
        return
    last_msg[user_id] = now
    text = message.text.lower()

    if message.chat.type != "private" and is_vip(user_id) and text:
        first_word = text.split()[0].lstrip("/!") if text else ""
        if first_word in MRP and MRP[first_word]["owner"] == user_id:
            await message.answer(f"🔹 <b>{html.quote(first_word)}</b>\n{html.quote(MRP[first_word]['text'])}", parse_mode="HTML")
            return

    if text.startswith("!видео") or text.startswith("!video"):
        await cmd_video(message)
        return

    for alias, region in ALIASES.items():
        if text.startswith(alias):
            await message.answer(f"📦 <b>{region}</b> — выбери файл:", reply_markup=region_menu(region), parse_mode="HTML")
            return

    if "как установить" in text or "установка" in text or "установить софт" in text:
        await message.answer(FAQ["как установить"], parse_mode="HTML", disable_web_page_preview=True)
        return

    for key, answer in FAQ.items():
        if key in text:
            await message.answer(answer, parse_mode="HTML", disable_web_page_preview=True)
            return

    if message.chat.type == "private":
        QUESTIONS.append({"id": user_id, "name": message.from_user.first_name, "username": message.from_user.username, "text": message.text})
        vip_mark = " 💎 VIP" if is_vip(user_id) else ""
        question = (
            f"❓ <b>Вопрос от пользователя</b>{vip_mark}\n\n"
            f"👤 {html.quote(message.from_user.first_name)} (@{html.quote(message.from_user.username or '')})\n\n"
            f"{html.quote(message.text)}"
        )
        sent = False
        try:
            await bot.send_message(MAIN_ADMIN, question, reply_markup=reply_kb(user_id), parse_mode="HTML")
            sent = True
        except Exception: pass
        if sent:
            await message.answer("📨 <b>Вопрос отправлен!</b>\n\nАдминистрация скоро ответит.", parse_mode="HTML")
        else:
            await message.answer("🤔 Не понял вопрос. Попробуй:\n• <code>!гл</code>, <code>!вн</code>, <code>!кр</code>\n• /versions\n• /help", parse_mode="HTML")


# ================= ЗАПУСК =================
async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    me = await bot.get_me()
    print(f"✅ Бот запущен: @{me.username}")
    asyncio.create_task(auto_remove_warns_task())
    asyncio.create_task(auto_remove_vip_task())
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
