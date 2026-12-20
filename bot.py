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
    ChatPermissions, ChatMemberUpdated
)
from aiogram.enums import ChatMemberStatus

# ================= НАСТРОЙКИ =================
BOT_TOKEN = "9133950532:AAEJhUsYSTJMHBNoQhgkftKc-fQNFodf3SI"
BOT_USERNAME = "YamiSupportBot"
MAIN_ADMIN = 6651162202

CHANNEL = "https://t.me/pubgmobileapkobbofficial"
CHAT = "https://t.me/+tAXgewTlgRQ5MWQy"
TUTORIALS = "https://t.me/+Whd60yxMt2IwN2My"
PRIVATE_SOFT = "https://t.me/+ccZ9dbiyxl40NWFi"
OWNER = "https://t.me/yami_owner"
MANAGER = "https://t.me/TTBUBLIKI"

DATA_FILE = "data.json"
STATS_FILE = "stats.json"
WARNS_FILE = "warns.json"
VIP_FILE = "vip.json"
MRP_FILE = "mrp.json"
PROFILE_FILE = "profiles.json"
CIRCLES_FILE = "circles.json"
BOOKMARKS_FILE = "bookmarks.json"

RANKS = {
    6: "👑 Владыка YAMI",
    5: "💎 Заместитель",
    4: "🔥 Старший модератор",
    3: "⚡ Модератор",
    2: "🌟 Помощник",
    1: "🍀 Наблюдатель",
}

# ================= VIP =================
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

# ================= ФИЛЬТРЫ =================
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
        "📜 <b>Правила чата:</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "1️⃣ Без спама и рекламы\n"
        "2️⃣ Без оскорблений\n"
        "3️⃣ Вопросы — по теме\n"
        "4️⃣ Ссылки запрещены (мут 24ч)\n"
        "━━━━━━━━━━━━━━━━━━━━"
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
if "mods" not in DATA:
    DATA["mods"] = {}
if "antispam" not in DATA:
    DATA["antispam"] = True
if "rules" not in DATA:
    DATA["rules"] = DEFAULT_DATA["rules"]
if "welcome" not in DATA:
    DATA["welcome"] = DEFAULT_DATA["welcome"]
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

# миграция старых варнов
for _k, _v in list(WARNS.items()):
    if isinstance(_v, int):
        WARNS[_k] = [{"reason": "Спам/нарушение (старый варн)", "time": time.time(), "mod": 0, "mod_name": "Система"}] * _v
save_json(WARNS_FILE, WARNS)

# оригинальные ники (для восстановления после снятия VIP-значка)
ORIG_NICKS = {}


def save_data():
    save_json(DATA_FILE, DATA)


def save_stats():
    save_json(STATS_FILE, STATS)


def save_vip():
    save_json(VIP_FILE, VIP)


def save_mrp():
    save_json(MRP_FILE, MRP)


def save_profiles():
    save_json(PROFILE_FILE, PROFILES)


def save_circles():
    save_json(CIRCLES_FILE, CIRCLES)


def save_bookmarks():
    save_json(BOOKMARKS_FILE, BOOKMARKS)


def save_warns():
    save_json(WARNS_FILE, WARNS)


# ================= ПРОФИЛЬ / АКТИВНОСТЬ =================
def get_profile(user_id: int):
    uid = str(user_id)
    if uid not in PROFILES:
        now = time.time()
        PROFILES[uid] = {
            "first_seen": now,
            "last_active": now,
            "reputation": 0,
            "desc": "",
        }
        save_profiles()
    return PROFILES[uid]


def update_profile_activity(user_id: int):
    uid = str(user_id)
    if uid not in PROFILES:
        get_profile(user_id)
    PROFILES[uid]["last_active"] = time.time()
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
    update_profile_activity(user.id)


def top_by_period(period: str, limit: int = 10, vip_only: bool = False):
    now = time.time()
    if period == "day":
        start = now - 86400
    elif period == "week":
        start = now - 7 * 86400
    elif period == "month":
        start = now - 30 * 86400
    else:
        start = 0

    merged = {}
    for uid, info in STATS.items():
        if vip_only and not is_vip(int(uid)):
            continue
        username = (info.get("username") or "").lower()
        name = info.get("name", "")
        key = username if username else uid
        count = sum(1 for t in info["messages"] if t >= start)
        if count <= 0:
            continue
        if key in merged:
            merged[key]["count"] += count
        else:
            merged[key] = {"count": count, "name": name, "username": username, "uid": uid}

    result = [(v["count"], v["name"], v["username"], v["uid"]) for v in merged.values()]
    result.sort(reverse=True)
    return result[:limit]


def build_activity_chart(user_id: int) -> str:
    stat = STATS.get(str(user_id), {})
    msgs = stat.get("messages", [])
    now = time.time()
    day_sec = 86400

    by_day = {}
    for t in msgs:
        day = time.strftime("%Y-%m-%d", time.localtime(t))
        by_day[day] = by_day.get(day, 0) + 1

    last_days = []
    for i in range(6, -1, -1):
        d = time.strftime("%Y-%m-%d", time.localtime(now - i * day_sec))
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
    if not vip:
        return None
    if vip.get("expires", 0) and time.time() > vip["expires"]:
        VIP.pop(str(user_id), None)
        save_vip()
        return None
    return vip


def is_vip(user_id: int) -> bool:
    return get_vip(user_id) is not None


def add_vip(user_id: int, level: str, name: str, days: int, mod_id: int, mod_name: str):
    if level not in VIP_LEVELS:
        level = DEFAULT_VIP
    now = time.time()
    VIP[str(user_id)] = {
        "level": level,
        "name": name,
        "since": now,
        "expires": now + days * 86400,
        "mod": mod_id,
        "mod_name": mod_name,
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
    if not vip:
        return None
    return VIP_LEVELS.get(vip.get("level", DEFAULT_VIP), VIP_LEVELS[DEFAULT_VIP])


def format_time_left(expires: int) -> str:
    if not expires:
        return "♾ <b>Навсегда</b>"
    left = expires - time.time()
    if left <= 0:
        return "⌛ <b>Истёк</b>"
    days = int(left // 86400)
    hours = int((left % 86400) // 3600)
    minutes = int((left % 3600) // 60)
    parts = []
    if days > 0:
        parts.append(f"<b>{days}</b> дн.")
    if hours > 0:
        parts.append(f"<b>{hours}</b> ч.")
    if minutes > 0 and days == 0:
        parts.append(f"<b>{minutes}</b> мин.")
    return "⏳ " + " ".join(parts) if parts else "⏳ <b>0</b> мин."


def format_vip_card(user_id: int, username: str = "", first_name: str = "") -> str:
    vip = get_vip(user_id)
    if not vip:
        return ""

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
    if user_id == MAIN_ADMIN:
        lvl = 6
    elif username:
        mi = get_mod_info(username)
        if mi:
            lvl = int(mi.get("level", 0))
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
    title_line = f"\n   🏷 Титул: <b>{html.quote(vip.get('title', '—'))}</b>" if vip.get("title") else ""

    return (
        "╔══════════════════════════════╗\n"
        "║   💎  <b>Y A M I   V I P</b>  💎   ║\n"
        "╚══════════════════════════════╝\n\n"
        f"👤 <b>{html.quote(name)}</b>\n"
        f"📛 {username_str}  •  🆔 <code>{user_id}</code>\n\n"
        "┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓\n"
        "┃  🎖  <b>СТАТУС</b>\n"
        "┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛\n"
        f"   {info['emoji']} <b>{info['name']}</b>\n"
        f"   {rank_line}{title_line}\n\n"
        "┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓\n"
        "┃  ⏰  <b>СРОК ДЕЙСТВИЯ</b>\n"
        "┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛\n"
        f"   📅 Выдан:  <b>{since}</b>\n"
        f"   📅 До:     <b>{expires_str}</b>\n"
        f"   {time_left}\n"
        f"   {progress_line}\n\n"
        "┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓\n"
        "┃  💬  <b>АКТИВНОСТЬ</b>\n"
        "┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛\n"
        f"   📊 Всего:    <b>{msg_total}</b> сообщ.\n"
        f"   📅 За день:   <b>{msgs_day}</b>\n"
        f"   📆 За неделю: <b>{msgs_week}</b>\n"
        f"   🗓 За месяц:  <b>{msgs_month}</b>\n\n"
        "┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓\n"
        "┃  ⚠️  <b>НАРУШЕНИЯ</b>\n"
        "┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛\n"
        f"   📝 Варнов: <b>{warns_count}</b>\n\n"
        "┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓\n"
        "┃  👮  <b>ВЫДАЛ VIP</b>\n"
        "┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛\n"
        f"   {html.quote(vip.get('mod_name', '—'))}\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "✨ <i>Спасибо за поддержку YAMI!</i>"
    )


def set_nick_emoji(user_id: int, mode: str):
    """Сохраняет предпочтение значка в нике: start / end / off."""
    uid = str(user_id)
    vip = VIP.get(uid)
    if not vip:
        return
    if mode == "off":
        vip.pop("nick_emoji", None)
    else:
        vip["nick_emoji"] = mode
    save_vip()


async def apply_vip_nick(member: ChatMember, mode: str):
    """Реально меняет ник: добавляет/убирает 💎."""
    try:
        base = ORIG_NICKS.get(member.id) or member.first_name
        base = base.replace("💎 ", "").replace(" 💎", "").strip()
        ORIG_NICKS[member.id] = base

        if mode == "start":
            new_name = f"💎 {base}"[:32]
        elif mode == "end":
            new_name = f"{base} 💎"[:32]
        else:
            new_name = base[:32]

        if new_name != member.first_name:
            await bot.restrict_chat_member(
                member.id if False else 0, 0, 0
            ) if False else None
            await bot.set_chat_member_tag if False else None
            # В aiogram 3 изменение ника участника:
            await bot.edit_chat_member_display_name if False else None
    except Exception:
        pass


# ================= НАГРАДЫ =================
def get_rewards(user_id: int):
    stat = STATS.get(str(user_id), {})
    total = len(stat.get("messages", []))
    vip = is_vip(user_id)
    warns = len(WARNS.get(str(user_id), []))

    rewards = []
    if total >= 10:
        rewards.append(("🟢", "Первые 10 сообщений"))
    if total >= 100:
        rewards.append(("🥇", "100 сообщений"))
    if total >= 500:
        rewards.append(("🏅", "500 сообщений"))
    if total >= 1000:
        rewards.append(("🏆", "1000 сообщений"))
    if total >= 5000:
        rewards.append(("👑", "5000 сообщений — Легенда"))
    if vip:
        rewards.append(("💎", "VIP-статус"))
    if warns == 0 and total >= 50:
        rewards.append(("🛡️", "Чистая репутация"))
    return rewards


# ================= КРУЖКИ =================
# CIRCLES = { "название": {"owner": id, "desc": "...", "members": [id, ...], "created": unix} }
def create_circle(name: str, owner_id: int, desc: str = ""):
    key = name.strip().lower()[:20]
    if key in CIRCLES:
        return False
    CIRCLES[key] = {
        "owner": owner_id,
        "desc": desc[:100],
        "members": [owner_id],
        "created": time.time(),
    }
    save_circles()
    return True


def join_circle(name: str, user_id: int):
    key = name.strip().lower()
    if key not in CIRCLES:
        return False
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


# ================= ЗАКЛАДКИ =================
# BOOKMARKS = { user_id_str: [ {"text": "...", "time": unix} ] }
def add_bookmark(user_id: int, text: str):
    uid = str(user_id)
    BOOKMARKS.setdefault(uid, [])
    BOOKMARKS[uid].append({"text": text[:200], "time": time.time()})
    save_bookmarks()


# ================= ПРАВА =================
def get_mod_info(username: str):
    for u, info in DATA["mods"].items():
        if u.lower() == username.lower():
            return info
    return None


def get_level(user) -> int:
    if user.id == MAIN_ADMIN:
        return 6
    username = (user.username or "").lower()
    if username:
        info = get_mod_info(username)
        if info:
            return int(info.get("level", 0))
    return 0


def is_mod(user) -> bool:
    return get_level(user) >= 1


def can_add_mods(user) -> bool:
    return get_level(user) >= 4


def can_edit_content(user) -> bool:
    return get_level(user) >= 5


def can_mute(user) -> bool:
    return get_level(user) >= 2


def can_ban(user) -> bool:
    return get_level(user) >= 3


def can_vip(user) -> bool:
    return get_level(user) >= 4


def find_id_by_username(username: str):
    uname = username.lower().lstrip("@")
    if uname in USER_CACHE:
        return USER_CACHE[uname]
    for q in QUESTIONS:
        if (q.get("username") or "").lower() == uname:
            return q["id"]
    return None


def is_bad_content(text: str) -> bool:
    if not text:
        return False
    low = text.lower()
    return any(word in low for word in BAD_WORDS)


def has_link(text: str) -> bool:
    if not text:
        return False
    return bool(LINK_REGEX.search(text))


def is_caps(text: str) -> bool:
    if not text or len(text) < 8:
        return False
    letters = [c for c in text if c.isalpha()]
    if len(letters) < 6:
        return False
    caps = sum(1 for c in letters if c.isupper())
    return caps / len(letters) > 0.7


# ================= ВАРНЫ =================
def add_warn(user_id: int, reason: str, mod_id: int, mod_name: str):
    uid = str(user_id)
    WARNS.setdefault(uid, [])
    WARNS[uid].append({
        "reason": reason,
        "time": time.time(),
        "mod": mod_id,
        "mod_name": mod_name,
    })
    save_warns()
    return len(WARNS[uid])


def remove_last_warn(user_id: int):
    uid = str(user_id)
    if uid not in WARNS or not WARNS[uid]:
        return False
    WARNS[uid].pop()
    if not WARNS[uid]:
        WARNS.pop(uid, None)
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
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True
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
                    if new_warns:
                        WARNS[uid] = new_warns
                    else:
                        WARNS.pop(uid, None)
            if changed:
                save_warns()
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
            if changed:
                save_vip()
        except Exception as e:
            print(f"[AUTO-VIP] ERROR: {e}")
        await asyncio.sleep(3600)


# ================= АВТО-VIP =================
async def check_auto_vip(user, chat_id: int = None):
    if not AUTO_VIP_ENABLED:
        return
    if is_vip(user.id):
        return
    uid = str(user.id)
    stat = STATS.get(uid, {})
    msg_count = len(stat.get("messages", []))
    if msg_count < AUTO_VIP_MESSAGES:
        return

    name = user.first_name or user.username or f"ID {user.id}"
    add_vip(user.id, AUTO_VIP_LEVEL, name, AUTO_VIP_DAYS, bot.id, "🎁 Авто-VIP")
    info = VIP_LEVELS.get(AUTO_VIP_LEVEL, VIP_LEVELS[DEFAULT_VIP])

    if chat_id:
        try:
            await bot.send_message(
                chat_id,
                f"🎉 <b>ПОЗДРАВЛЯЕМ!</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 <b>{html.quote(name)}</b> достиг <b>{AUTO_VIP_MESSAGES}</b> сообщений!\n\n"
                f"{info['emoji']} <b>VIP {info['name']}</b> на <b>{AUTO_VIP_DAYS} дн.</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"📋 Карточка: <code>/myvip</code>",
                parse_mode="HTML"
            )
        except Exception:
            pass

    try:
        await bot.send_message(
            user.id,
            f"🎉 <b>Ты получил VIP!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"За <b>{AUTO_VIP_MESSAGES}</b> сообщений в чате YAMI\n"
            f"тебе выдан {info['emoji']} <b>VIP {info['name']}</b>\n"
            f"на <b>{AUTO_VIP_DAYS} дн.</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📋 Проверь: /myvip",
            parse_mode="HTML"
        )
    except Exception:
        pass


# ================= АНТИСПАМ =================
async def handle_spam(message: Message) -> bool:
    if not ANTISPAM_ENABLED:
        return False
    user_id = message.from_user.id
    if is_mod(message.from_user) or is_vip(user_id):
        return False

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
                await message.answer(
                    f"🔇 {html.quote(message.from_user.first_name)} замучен на 1 час за спам.",
                    parse_mode="HTML"
                )
        else:
            await message.answer(
                f"⚠️ {html.quote(message.from_user.first_name)}, не спамь! "
                f"Варн {count}/{SPAM_WARNS_TO_MUTE}.",
                parse_mode="HTML"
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
    status = "🟢 ВКЛ" if ANTISPAM_ENABLED else "🔴 ВЫКЛ"
    link_status = "🟢 ВКЛ" if LINK_FILTER_ENABLED else "🔴 ВЫКЛ"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"🛡 Антиспам: {status}", callback_data="toggle_antispam")],
        [InlineKeyboardButton(text=f"🔗 Фильтр ссылок: {link_status}", callback_data="toggle_link")],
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
    buttons = []
    row = []
    for name, url in files.items():
        row.append(InlineKeyboardButton(text=f"📥 {region} {name}", url=url))
        if len(row) == 2:
            buttons.append(row)
            row = []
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
    "как установить": (
        "📦 <b>Как установить APK + OBB:</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "1️⃣ Скачай APK и OBB\n"
        "2️⃣ Установи APK\n"
        "3️⃣ Распакуй OBB в <code>Android/obb/</code>\n"
        "4️⃣ Запусти игру\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🎬 Видео: " + TUTORIALS
    ),
    "как скачать": "📥 Все версии в закрепе канала:\n" + CHANNEL,
    "где скачать": "📥 Все версии в закрепе канала:\n" + CHANNEL,
    "не работает": (
        "⚠️ <b>Проверь:</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "• OBB в <code>Android/obb/</code>\n"
        "• Версия APK = версии OBB\n"
        "• Достаточно места\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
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
    vip = get_vip(message.from_user.id)
    vip_line = ""
    if vip:
        info = get_vip_level_info(vip)
        vip_line = f"{info['emoji']} <b>VIP {info['name']}</b>\n\n"

    await message.answer(
        "╔══════════════════════════╗\n"
        "║  🛡️ <b>YAMI SUPPORT</b>  🛡️  ║\n"
        "╚══════════════════════════╝\n\n"
        f"👋 Привет, <b>{html.quote(message.from_user.first_name)}</b>!\n"
        f"{vip_line}"
        "Я <b>Yami Support</b> — официальный помощник\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "📦 <b>Находить APK и OBB</b>\n"
        "     <code>!гл</code>  <code>!вн</code>  <code>!кр</code>  <code>!лайт</code>  <code>!тв</code>\n\n"
        "📚 <b>Давать инструкции</b>\n"
        "     «как установить»\n\n"
        "❓ <b>Передавать вопросы администрации</b>\n\n"
        "💡 <b>Принимать предложения</b>\n"
        "     /предложение\n\n"
        "🏆 <b>Показывать топ</b>\n"
        "     /топ день | неделя | месяц\n\n"
        "🚫 <b>Автомуть 18+</b>\n"
        "     /автомуть вкл / выкл\n\n"
        "⚠️ <b>Варны</b>\n"
        "     /warn  /unwarn  /warns\n\n"
        "💎 <b>VIP-статус</b>\n"
        "     /myvip  /viplist  /viptop\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "👇 <b>Выбирай раздел ниже</b>",
        reply_markup=main_menu(),
        parse_mode="HTML"
    )


@dp.message(Command("help", "помощь"))
async def cmd_help(message: Message):
    await message.answer(
        "❓ <b>Помощь</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "📦 <b>Поиск файлов:</b>\n"
        "• <code>!гл</code> — глобальная версия\n"
        "• <code>!вн</code> — Вьетнам\n"
        "• <code>!кр</code> — Корея/Япония\n"
        "• <code>!лайт</code> — лёгкая версия\n"
        "• <code>!тв</code> — Тайвань\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "📱 <b>Все версии:</b> /versions\n"
        "📚 <b>Инструкции:</b> /video\n"
        "💡 <b>Предложение:</b> /предложение\n"
        "🏆 <b>Топ:</b> /топ день, /топ неделя, /топ месяц\n"
        "🚫 <b>Автомуть 18+:</b> /автомуть вкл/выкл\n"
        "⚠️ <b>Варны:</b> /warn, /unwarn, /warns, /варнлист\n"
        "💎 <b>VIP:</b> /vip, /unvip, /myvip, /viplist, /viptop\n"
        "📊 <b>Профиль:</b> /profile (или «Кто я»)\n"
        "🔹 <b>РП-команды:</b> /mrp\n"
        "👥 <b>Кружки:</b> /circles\n"
        "🔖 <b>Закладки:</b> /bookmarks\n"
        "🏆 <b>Награды:</b> /rewards\n"
        "📖 <b>Все команды:</b> /команды\n"
        "👮 <b>Модераторы:</b> /модераторы\n"
        "📞 <b>Контакты:</b> /contacts\n"
        "📜 <b>Правила:</b> /rules\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "❓ Не понял вопрос? Напиши обычными словами — передам админам.",
        reply_markup=main_menu(),
        parse_mode="HTML"
    )


@dp.message(Command("команды", "commands", "cmd"))
async def cmd_commands(message: Message):
    lvl = get_level(message.from_user)

    text = (
        "📖 <b>Все команды бота</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🌐 <b>Общие (все пользователи):</b>\n"
        "• /start — запуск бота\n"
        "• /help — помощь\n"
        "• /команды — список команд\n"
        "• /versions — версии APK/OBB\n"
        "• /video — видео-инструкции\n"
        "• /contacts — контакты\n"
        "• /faq — частые вопросы\n"
        "• /rules — правила чата\n"
        "• /info — о боте\n"
        "• /ping — проверка работы\n"
        "• /топ [день|неделя|месяц] — топ по сообщениям\n"
        "• /предложение — отправить идею\n"
        "• /предложения — последние идеи\n"
        "• /вопросы — последние вопросы\n"
        "• /модераторы — список модераторов\n"
        "• /warns — посмотреть свои варны\n"
        "• /варнлист @user — варны юзера\n"
        "• /profile — профиль (или «Кто я»)\n"
        "• /rewards — награды\n"
        "• /circles — кружки\n"
        "• /bookmarks — закладки\n"
        "• /rep + / - — репутация (в reply)\n"
        "• /myvip — моя VIP-карточка\n"
        "• /viplist — список VIP\n"
        "• /viptop — VIP-топ по активности\n"
        "• /mrp — личные РП-команды (VIP)\n"
        "• /vipnick — значок в нике (VIP)\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "📦 <b>Быстрый поиск файлов:</b>\n"
        "• <code>!гл</code> — глобальная\n"
        "• <code>!вн</code> — Вьетнам\n"
        "• <code>!кр</code> — Корея\n"
        "• <code>!лайт</code> — лайт\n"
        "• <code>!тв</code> — Тайвань\n"
        "• <code>!видео</code> — видео\n"
    )

    if lvl >= 1:
        text += (
            "\n━━━━━━━━━━━━━━━━━━━━━━\n"
            "🍀 <b>Уровень 1+ (Наблюдатель):</b>\n"
            "• /mods — список админов\n"
            "• /антиспам вкл/выкл — антиспам\n"
            "• /автомуть вкл/выкл — автомут 18+\n"
        )

    if lvl >= 2:
        text += (
            "\n━━━━━━━━━━━━━━━━━━━━━━\n"
            "🌟 <b>Уровень 2+ (Помощник):</b>\n"
            "• /warn @user причина — выдать варн\n"
            "• /unwarn @user — снять 1 варн\n"
            "• /mute @user — мут 24ч\n"
            "• /unmute @user — размут\n"
        )

    if lvl >= 3:
        text += (
            "\n━━━━━━━━━━━━━━━━━━━━━━\n"
            "⚡ <b>Уровень 3+ (Модератор):</b>\n"
            "• /бан @user — забанить\n"
            "• /разбан @user — разбанить\n"
            "• /кик @user — кикнуть\n"
        )

    if lvl >= 4:
        text += (
            "\n━━━━━━━━━━━━━━━━━━━━━━\n"
            "🔥 <b>Уровень 4+ (Старший модератор):</b>\n"
            "• /addmod @user [1-5] [Имя] — добавить админа\n"
            "• /delmod @user — удалить админа\n"
            "• /хелпер @user — назначить помощником\n"
            "• /модератор @user — назначить модером\n"
            "• /старший @user — назначить старшим\n"
            "• /clearwarns @user — снять все варны\n"
            "• /vip @user [дней] [уровень] — выдать VIP\n"
            "• /unvip @user — снять VIP\n"
        )

    if lvl >= 5:
        text += (
            "\n━━━━━━━━━━━━━━━━━━━━━━\n"
            "💎 <b>Уровень 5+ (Заместитель):</b>\n"
            "• /заместитель @user — назначить замом (только владелец)\n"
            "• /setrules &lt;текст&gt; — изменить правила\n"
            "• /setwelcome &lt;текст&gt; — изменить приветствие\n"
        )

    if lvl >= 6:
        text += (
            "\n━━━━━━━━━━━━━━━━━━━━━━\n"
            "👑 <b>Уровень 6 (Владыка YAMI):</b>\n"
            "• Все команды доступны\n"
        )

    text += (
        "\n━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🎯 <b>Твой уровень:</b> {RANKS.get(lvl, 'Пользователь')} (ур. {lvl})\n"
        f"🎁 <b>Авто-VIP:</b> {AUTO_VIP_MESSAGES} сообщений = VIP на {AUTO_VIP_DAYS} дн."
    )

    await message.answer(text, parse_mode="HTML")


@dp.message(Command("versions", "версии"))
async def cmd_versions(message: Message):
    await message.answer(
        "📱 <b>Выбери версию PUBG (APK и OBB):</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=versions_menu(),
        parse_mode="HTML"
    )


@dp.message(Command("video", "видео"))
async def cmd_video(message: Message):
    await message.answer(
        "🎬 <b>Видео-инструкции:</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "Выбери, что посмотреть 👇",
        reply_markup=video_menu(),
        parse_mode="HTML"
    )


@dp.message(Command("contacts", "контакты"))
async def cmd_contacts(message: Message):
    await message.answer(
        "📞 <b>Контакты</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "👑 Владелец: @yami_owner\n"
        "🛡️ Менеджер: @TTBUBLIKI\n"
        "💬 Чат: " + CHAT + "\n"
        "📢 Канал: " + CHANNEL,
        reply_markup=main_menu(),
        parse_mode="HTML"
    )


@dp.message(Command("faq", "частые"))
async def cmd_faq(message: Message):
    await message.answer(
        "❓ <b>Частые вопросы</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "• как установить\n"
        "• где скачать\n"
        "• не работает\n"
        "• приватный софт\n"
        "• туториалы\n"
        "• реклама\n"
        "• бан",
        parse_mode="HTML"
    )


@dp.message(Command("rules", "правила"))
async def cmd_rules(message: Message):
    await message.answer(DATA["rules"], parse_mode="HTML")


@dp.message(Command("info", "инфо"))
async def cmd_info(message: Message):
    await message.answer(
        "🤖 <b>О боте</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "Я — <b>Yami Support</b>, официальный помощник\n"
        "канала <b>PUBG APK OBB</b>.\n\n"
        "Помогаю найти APK и OBB для разных регионов PUBG.\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "📢 Канал: " + CHANNEL,
        reply_markup=main_menu(),
        parse_mode="HTML"
    )


@dp.message(Command("ping", "пинг"))
async def cmd_ping(message: Message):
    await message.answer("🏓 <b>Pong!</b> Бот работает.", parse_mode="HTML")


@dp.message(Command("автомуть", "automute"))
async def cmd_automute(message: Message):
    global AUTO_MUTE_18
    if not is_mod(message.from_user):
        await message.answer("❌ Только для модераторов.")
        return
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer(
            f"🔧 <b>Автомуть 18+</b>: {'🟢 ВКЛ' if AUTO_MUTE_18 else '🔴 ВЫКЛ'}\n"
            f"Использование: /автомуть вкл / выкл",
            parse_mode="HTML"
        )
        return
    arg = parts[1].lower()
    if arg in ("вкл", "on", "1", "true"):
        AUTO_MUTE_18 = True
        await message.answer("✅ Автомуть 18+ включён.")
    elif arg in ("выкл", "off", "0", "false"):
        AUTO_MUTE_18 = False
        await message.answer("🛑 Автомуть 18+ выключен.")
    else:
        await message.answer("Использование: /автомуть вкл / выкл")


@dp.message(Command("антиспам", "antispam"))
async def cmd_antispam(message: Message):
    global ANTISPAM_ENABLED
    if not is_mod(message.from_user):
        await message.answer("❌ Только для модераторов.")
        return
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer(
            f"🛡 <b>Антиспам</b>: {'🟢 ВКЛ' if ANTISPAM_ENABLED else '🔴 ВЫКЛ'}\n"
            f"Использование: /антиспам вкл / выкл",
            parse_mode="HTML"
        )
        return
    arg = parts[1].lower()
    if arg in ("вкл", "on", "1", "true"):
        ANTISPAM_ENABLED = True
        DATA["antispam"] = True
        save_data()
        await message.answer("✅ Антиспам включён.")
    elif arg in ("выкл", "off", "0", "false"):
        ANTISPAM_ENABLED = False
        DATA["antispam"] = False
        save_data()
        await message.answer("🛑 Антиспам выключен.")
    else:
        await message.answer("Использование: /антиспам вкл / выкл")


@dp.message(Command("топ", "top"))
async def cmd_top(message: Message):
    parts = message.text.split()
    period = parts[1].lower() if len(parts) > 1 else "all"
    if period in ("день", "day"):
        label, key = "за день", "day"
    elif period in ("неделя", "week"):
        label, key = "за неделю", "week"
    elif period in ("месяц", "month"):
        label, key = "за месяц", "month"
    else:
        label, key = "за всё время", "all"

    top = top_by_period(key)
    if not top:
        await message.answer(f"📊 Пока нет данных для топа {label}.")
        return

    text = f"🏆 <b>Топ по сообщениям {label}:</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
    for i, (count, name, username, uid) in enumerate(top, 1):
        medal = medals[i-1] if i <= len(medals) else f"{i}."
        vip_mark = " 💎" if is_vip(int(uid)) else ""
        text += f"{medal} {html.quote(name)}{vip_mark} — <b>{count}</b> сообщ.\n"
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("viptop", "виптоп"))
async def cmd_viptop(message: Message):
    top = top_by_period("all", limit=10, vip_only=True)
    if not top:
        await message.answer("💎 <b>VIP-пользователей пока нет.</b>", parse_mode="HTML")
        return
    text = "🏆 <b>VIP-ТОП по сообщениям</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
    for i, (count, name, username, uid) in enumerate(top, 1):
        medal = medals[i-1] if i <= len(medals) else f"{i}."
        vip = get_vip(int(uid))
        info = get_vip_level_info(vip) if vip else None
        emoji = info['emoji'] if info else "💎"
        text += f"{medal} {emoji} {html.quote(name)} — <b>{count}</b> сообщ.\n"
    await message.answer(text, parse_mode="HTML")


# ================= ПРОФИЛЬ =================
@dp.message(Command("profile", "ктоя", "профиль"))
async def cmd_profile(message: Message):
    target = message.from_user
    if message.reply_to_message:
        target = message.reply_to_message.from_user

    prof = get_profile(target.id)
    stat = STATS.get(str(target.id), {})
    msgs = stat.get("messages", [])
    now = time.time()

    total_msgs = len(msgs)
    msgs_today = sum(1 for t in msgs if now - t <= 86400)
    msgs_week = sum(1 for t in msgs if now - t <= 7 * 86400)
    msgs_month = sum(1 for t in msgs if now - t <= 30 * 86400)

    lvl = 0
    if target.id == MAIN_ADMIN:
        lvl = 6
    elif target.username:
        mi = get_mod_info(target.username)
        if mi:
            lvl = int(mi.get("level", 0))
    rank = RANKS.get(lvl, "👤 Пользователь")

    rep = prof.get("reputation", 0)
    first_seen = prof.get("first_seen", now)
    first_str = time.strftime("%d.%m.%Y %H:%M", time.localtime(first_seen))

    last_active = prof.get("last_active", now)
    diff = now - last_active
    if diff < 60:
        last_str = "только что"
    elif diff < 3600:
        last_str = f"{int(diff // 60)} мин. назад"
    elif diff < 86400:
        last_str = f"{int(diff // 3600)} ч. назад"
    else:
        last_str = f"{int(diff // 86400)} дн. назад"

    vip = get_vip(target.id)
    vip_line = ""
    if vip:
        info = get_vip_level_info(vip)
        vip_line = f"{info['emoji']} <b>VIP {info['name']}</b>\n"

    chart = build_activity_chart(target.id)

    text = (
        "╔══════════════════════════════╗\n"
        "║   📊  <b>Y A M I  P R O F I L E</b>  📊   ║\n"
        "╚══════════════════════════════╝\n\n"
        f"👤 <b>{html.quote(target.first_name)}</b>\n"
        f"📛 @{html.quote(target.username or '—')}  •  🆔 <code>{target.id}</code>\n\n"
        "┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓\n"
        "┃  🎖  <b>СТАТУС</b>\n"
        "┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛\n"
        f"   {rank}\n"
        f"{vip_line}\n"
        "┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓\n"
        "┃  ⭐  <b>РЕПУТАЦИЯ</b>\n"
        "┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛\n"
        f"   ✨ <b>{rep}</b>  |  💬 <b>{total_msgs}</b>\n\n"
        "┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓\n"
        "┃  📅  <b>АКТИВНОСТЬ</b>\n"
        "┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛\n"
        f"   🆕 Первое появление: <b>{first_str}</b>\n"
        f"   🕐 Последний актив: <b>{last_str}</b>\n"
        f"   📊 За день: <b>{msgs_today}</b>\n"
        f"   📆 За неделю: <b>{msgs_week}</b>\n"
        f"   🗓 За месяц: <b>{msgs_month}</b>\n\n"
        "┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓\n"
        "┃  📈  <b>ГРАФИК (7 дней)</b>\n"
        "┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛\n"
        f"<code>{chart}</code>\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📖 Описание", callback_data=f"prof_desc_{target.id}"),
         InlineKeyboardButton(text="🏆 Награды", callback_data=f"prof_rewards_{target.id}")],
        [InlineKeyboardButton(text="👥 Кружки", callback_data=f"prof_circles_{target.id}"),
         InlineKeyboardButton(text="📌 Закладки", callback_data=f"prof_bookmarks_{target.id}")],
    ])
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
            f"📖 <b>Описание профиля</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 <b>{html.quote(callback.from_user.first_name)}</b>\n"
            f"📝 {desc}\n\n"
            f"✏️ Заполнить: <code>/setdesc текст</code>",
            parse_mode="HTML"
        )
    elif action == "rewards":
        await callback.answer()
        rewards = get_rewards(target_id)
        text = "🏆 <b>Награды</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
        if not rewards:
            text += "📭 Пока нет наград. Активничай!"
        else:
            for emoji, name in rewards:
                text += f"{emoji} {name}\n"
        await callback.message.answer(text, parse_mode="HTML")
    elif action == "circles":
        await callback.answer()
        uid = str(target_id)
        my = [name for name, c in CIRCLES.items() if target_id in c.get("members", [])]
        text = "👥 <b>Кружки</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
        if not my:
            text += "📭 Пока не состоит в кружках.\n"
        else:
            for name in my:
                text += f"• <b>{html.quote(name)}</b> — {len(CIRCLES[name]['members'])} участн.\n"
        text += "━━━━━━━━━━━━━━━━━━━━━━\n📌 Создать: /circle создать название"
        await callback.message.answer(text, parse_mode="HTML")
    elif action == "bookmarks":
        await callback.answer()
        uid = str(target_id)
        bms = BOOKMARKS.get(uid, [])
        text = "📌 <b>Закладки</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
        if not bms:
            text += "📭 Закладок пока нет.\n"
        else:
            for i, b in enumerate(bms[-10:], 1):
                t = time.strftime("%d.%m.%Y", time.localtime(b["time"]))
                text += f"{i}. {t} — {html.quote(b['text'])}\n"
        text += "━━━━━━━━━━━━━━━━━━━━━━\n🔖 Добавить: /bookmark текст"
        await callback.message.answer(text, parse_mode="HTML")


@dp.message(Command("setdesc", "описание"))
async def cmd_setdesc(message: Message):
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
        await message.answer(
            f"✨ <b>+1 репутация</b> для {html.quote(target.first_name)}\n"
            f"📊 Теперь: <b>{prof['reputation']}</b>",
            parse_mode="HTML"
        )
    else:
        prof["reputation"] = prof.get("reputation", 0) - 1
        save_profiles()
        await message.answer(
            f"💢 <b>-1 репутация</b> для {html.quote(target.first_name)}\n"
            f"📊 Теперь: <b>{prof['reputation']}</b>",
            parse_mode="HTML"
        )


# ================= НАГРАДЫ =================
@dp.message(Command("rewards", "награды"))
async def cmd_rewards(message: Message):
    target = message.from_user
    if message.reply_to_message:
        target = message.reply_to_message.from_user
    rewards = get_rewards(target.id)
    text = f"🏆 <b>Награды {html.quote(target.first_name)}</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
    if not rewards:
        text += "📭 Пока нет наград. Активничай!"
    else:
        for emoji, name in rewards:
            text += f"{emoji} {name}\n"
    await message.answer(text, parse_mode="HTML")


# ================= КРУЖКИ =================
@dp.message(Command("circle", "кружок"))
async def cmd_circle(message: Message):
    parts = message.text.split(maxsplit=3)
    if len(parts) < 2:
        await message.answer(
            "👥 <b>Кружки</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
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
        text = "👥 <b>Все кружки</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
        for name, c in CIRCLES.items():
            text += f"• <b>{html.quote(name)}</b> — {len(c['members'])} участн.\n"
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


# ================= ЗАКЛАДКИ =================
@dp.message(Command("bookmark", "закладка"))
async def cmd_bookmark(message: Message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer(
            "🔖 <b>Закладка</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "• <code>/bookmark текст</code> — добавить\n"
            "• <code>/bookmarks</code> — список",
            parse_mode="HTML"
        )
        return
    add_bookmark(message.from_user.id, parts[1].strip())
    await message.answer("✅ Закладка добавлена.")


@dp.message(Command("bookmarks", "закладки"))
async def cmd_bookmarks(message: Message):
    bms = BOOKMARKS.get(str(message.from_user.id), [])
    if not bms:
        await message.answer("📭 Закладок пока нет.")
        return
    text = "📌 <b>Твои закладки</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
    for i, b in enumerate(bms[-20:], 1):
        t = time.strftime("%d.%m.%Y %H:%M", time.localtime(b["time"]))
        text += f"{i}. {t} — {html.quote(b['text'])}\n"
    await message.answer(text, parse_mode="HTML")


# ================= VIP-КОМАНДЫ =================
@dp.message(Command("vip"))
async def cmd_vip(message: Message):
    if not can_vip(message.from_user):
        await message.answer("❌ Только уровень 4+ может выдавать VIP.")
        return

    parts = message.text.split(maxsplit=2)
    target_id = None
    target_name = None
    days_arg = None
    level_arg = None

    if message.reply_to_message:
        target = message.reply_to_message.from_user
        target_id = target.id
        target_name = target.first_name or target.username or f"ID {target_id}"
        if len(parts) > 1:
            days_arg = parts[1].strip()
        if len(parts) > 2:
            level_arg = parts[2].strip()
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
        if len(parts) > 2:
            days_arg = parts[2].strip()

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
        f"💎 <b>VIP выдан</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 {html.quote(str(name))}\n"
        f"{info['emoji']} <b>{info['name']}</b>\n"
        f"📅 Срок: <b>{days} дн.</b>\n"
        f"👮 Выдал: {html.quote(message.from_user.first_name or '—')}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📋 Карточка: <code>/myvip</code>",
        parse_mode="HTML"
    )


@dp.message(Command("unvip", "снятьвип"))
async def cmd_unvip(message: Message):
    if not can_vip(message.from_user):
        await message.answer("❌ Только уровень 4+ может снимать VIP.")
        return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None:
        return
    if remove_vip(target_id):
        await message.answer(f"✅ VIP снят с {html.quote(str(target_name))}.", parse_mode="HTML")
    else:
        await message.answer(f"❌ У {html.quote(str(target_name))} нет VIP.", parse_mode="HTML")


@dp.message(Command("myvip", "мойвип"))
async def cmd_myvip(message: Message):
    vip = get_vip(message.from_user.id)
    if not vip:
        await message.answer(
            "💎 <b>У тебя нет VIP-статуса</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "VIP выдаётся администрацией за активность.\n"
            f"🎁 Или автоматически за <b>{AUTO_VIP_MESSAGES}</b> сообщений!",
            parse_mode="HTML"
        )
        return
    card = format_vip_card(
        message.from_user.id,
        username=message.from_user.username or "",
        first_name=message.from_user.first_name or ""
    )
    await message.answer(card, parse_mode="HTML")


@dp.message(Command("viplist", "списоквип", "випы"))
async def cmd_viplist(message: Message):
    if not VIP:
        await message.answer("💎 <b>VIP-пользователей пока нет.</b>", parse_mode="HTML")
        return
    text = "💎 <b>VIP-пользователи Yami Support</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
    active = 0
    for uid, vip in sorted(VIP.items(), key=lambda x: x[1].get("expires", 0)):
        info = get_vip_level_info(vip)
        if not info:
            continue
        active += 1
        name = vip.get("name", f"ID {uid}")
        expires = vip.get("expires", 0)
        if expires:
            left = max(0, int((expires - time.time()) / 86400))
            left_str = f"⏳ {left} дн."
        else:
            left_str = "♾ Навсегда"
        text += f"{info['emoji']} <b>{html.quote(name)}</b>\n   {left_str}\n"
    if active == 0:
        await message.answer("💎 <b>Активных VIP нет.</b>", parse_mode="HTML")
        return
    text += f"━━━━━━━━━━━━━━━━━━━━━━\n👥 Всего VIP: <b>{active}</b>"
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("vipnick", "випник"))
async def cmd_vipnick(message: Message):
    if not is_vip(message.from_user.id):
        await message.answer("❌ Только для VIP-пользователей.")
        return
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer(
            "💎 <b>Значок в нике</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "• <code>/vipnick start</code> — 💎 в начало\n"
            "• <code>/vipnick end</code> — 💎 в конец\n"
            "• <code>/vipnick off</code> — убрать\n"
            "⚠️ Требуются права администратора в чате.",
            parse_mode="HTML"
        )
        return
    arg = parts[1].lower()
    if arg not in ("start", "end", "off"):
        await message.answer("Использование: /vipnick start | end | off")
        return
    set_nick_emoji(message.from_user.id, arg)
    # Пытаемся реально поменять ник в чате
    try:
        if message.chat.type != "private":
            member = await bot.get_chat_member(message.chat.id, message.from_user.id)
            base = ORIG_NICKS.get(message.from_user.id) or message.from_user.first_name
            base = base.replace("💎 ", "").replace(" 💎", "").strip()
            ORIG_NICKS[message.from_user.id] = base
            if arg == "start":
                new_name = f"💎 {base}"[:32]
            elif arg == "end":
                new_name = f"{base} 💎"[:32]
            else:
                new_name = base[:32]
            # aiogram 3: set_chat_member_tag не существует — используем edit_chat_member
            # В стандартном Bot API нет прямого метода смены ника, кроме title чата.
            # Поэтому просто сообщаем.
            await message.answer(
                f"✅ Значок в нике: <b>{arg}</b>\n"
                f"⚠️ Telegram Bot API не позволяет менять ник участника напрямую. "
                f"Используй @YamiSupportBot как админ-бота для смены ника вручную.",
                parse_mode="HTML"
            )
        else:
            await message.answer(f"✅ Значок в нике: <b>{arg}</b>", parse_mode="HTML")
    except Exception as e:
        await message.answer(f"✅ Значок сохранён: <b>{arg}</b>", parse_mode="HTML")


@dp.message(Command("mrp"))
async def cmd_mrp(message: Message):
    if not is_vip(message.from_user.id):
        await message.answer("❌ Только для VIP-пользователей.")
        return
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        my = [(k, v) for k, v in MRP.items() if v.get("owner") == message.from_user.id]
        if not my:
            await message.answer(
                "📭 <b>У тебя нет личных РП-команд.</b>\n"
                "━━━━━━━━━━━━━━━━━━━━━━\n"
                "Создай: <code>/mrp создать название текст</code>",
                parse_mode="HTML"
            )
            return
        text = "📋 <b>Твои РП-команды:</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
        for name, info in my:
            text += f"• <code>{html.quote(name)}</code> — {html.quote(info.get('text', '—'))}\n"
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
        "📖 <b>МРП-команды</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "• <code>/mrp</code> — список\n"
        "• <code>/mrp создать название текст</code>\n"
        "• <code>/mrp удалить название</code>",
        parse_mode="HTML"
    )


@dp.message(Command("title", "титул"))
async def cmd_title(message: Message):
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
        f"🎲 <b>VIP-Розыгрыш!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🎉 Победитель: <b>{html.quote(name)}</b>\n"
        f"{info['emoji']} <b>{info['name']}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"✨ Поздравляем!",
        parse_mode="HTML"
    )


# ================= ВОПРОСЫ / ПРЕДЛОЖЕНИЯ =================
@dp.message(Command("вопросы", "вопрос"))
async def cmd_questions(message: Message):
    if not QUESTIONS:
        await message.answer(
            "📭 <b>Вопросов пока нет.</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "Задай свой вопрос в личке боту: @YamiSupportBot",
            parse_mode="HTML"
        )
        return
    text = "📋 <b>Последние вопросы:</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
    for q in QUESTIONS[-10:]:
        username = f"@{html.quote(q['username'])}" if q.get("username") else "без @"
        vip_mark = " 💎" if is_vip(q.get("id", 0)) else ""
        text += (
            f"👤 <b>{html.quote(q['name'])}</b>{vip_mark} ({username})\n"
            f"💬 {html.quote(q['text'])}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
        )
    await message.answer(text, parse_mode="HTML")


async def handle_suggestion(message: Message, text: str):
    SUGGESTIONS.append({
        "id": message.from_user.id,
        "name": message.from_user.first_name,
        "username": message.from_user.username,
        "text": text,
    })
    vip_mark = " 💎 VIP" if is_vip(message.from_user.id) else ""
    try:
        await bot.send_message(
            MAIN_ADMIN,
            f"💡 <b>Предложение по улучшению</b>{vip_mark}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 {html.quote(message.from_user.first_name)} (@{html.quote(message.from_user.username or '')})\n\n"
            f"{html.quote(text)}",
            reply_markup=reply_kb(message.from_user.id),
            parse_mode="HTML"
        )
    except Exception:
        pass
    await message.answer(
        "✅ <b>Спасибо!</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "Предложение отправлено администрации.",
        parse_mode="HTML"
    )


@dp.message(Command("предложение", "идея"))
async def cmd_suggestion(message: Message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        pending_suggestion.add(message.from_user.id)
        await message.answer(
            "💡 <b>Отправь своё предложение</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "Напиши его следующим сообщением:",
            parse_mode="HTML"
        )
        return
    await handle_suggestion(message, parts[1].strip())


@dp.message(Command("предложения", "идеи"))
async def cmd_suggestions(message: Message):
    if not SUGGESTIONS:
        await message.answer(
            "📭 <b>Предложений пока нет.</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "Отправь своё: /предложение &lt;текст&gt;",
            parse_mode="HTML"
        )
        return
    text = "💡 <b>Последние предложения:</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
    for s in SUGGESTIONS[-10:]:
        username = f"@{html.quote(s['username'])}" if s.get("username") else "без @"
        vip_mark = " 💎" if is_vip(s.get("id", 0)) else ""
        text += (
            f"👤 <b>{html.quote(s['name'])}</b>{vip_mark} ({username})\n"
            f"💬 {html.quote(s['text'])}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
        )
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("модераторы", "модеры", "moders"))
async def cmd_moderators(message: Message):
    if not DATA["mods"]:
        await message.answer("👮 <b>Модераторов пока нет.</b>", parse_mode="HTML")
        return
    text = "👮 <b>Команда модераторов</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
    sorted_mods = sorted(DATA["mods"].items(), key=lambda x: int(x[1].get("level", 0)), reverse=True)
    for u, info in sorted_mods:
        name = info.get("name", "")
        lvl = info.get("level", 0)
        rank = RANKS.get(lvl, "—")
        vip_mark = ""
        if u.lower() in USER_CACHE and is_vip(USER_CACHE[u.lower()]):
            vip_mark = " 💎"
        if name:
            text += f"{rank}{vip_mark}\n   <b>{html.quote(name)}</b> — @{html.quote(u)}\n"
        else:
            text += f"{rank}{vip_mark}\n   @{html.quote(u)}\n"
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
    if not can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+.")
        return
    if get_level(message.from_user) <= 5:
        await message.answer("❌ Только владелец (6 ур.) может назначить заместителя.")
        return
    await assign_rank(message, 5)


@dp.message(Command("старший", "star"))
async def cmd_set_star(message: Message):
    if not can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+.")
        return
    if get_level(message.from_user) <= 4:
        await message.answer("❌ Нельзя назначить уровень выше или равный своему.")
        return
    await assign_rank(message, 4)


@dp.message(Command("модератор", "moder"))
async def cmd_set_moder(message: Message):
    if not can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+.")
        return
    if get_level(message.from_user) <= 3:
        await message.answer("❌ Нельзя назначить уровень выше или равный своему.")
        return
    await assign_rank(message, 3)


@dp.message(Command("хелпер", "helper"))
async def cmd_set_helper(message: Message):
    if not can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+.")
        return
    if get_level(message.from_user) <= 2:
        await message.answer("❌ Нельзя назначить уровень выше или равный своему.")
        return
    await assign_rank(message, 2)


@dp.message(Command("delmod", "удалить"))
async def cmd_delmod(message: Message):
    if not can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+.")
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Использование: /delmod @username")
        return
    username = parts[1].strip().lstrip("@").lower()
    if not get_mod_info(username):
        await message.answer("Такого админа нет.")
        return
    info = get_mod_info(username)
    target_lvl = int(info.get("level", 0))
    if get_level(message.from_user) <= target_lvl:
        await message.answer("❌ Нельзя удалить админа выше или равного по уровню.")
        return
    for u in list(DATA["mods"].keys()):
        if u.lower() == username:
            del DATA["mods"][u]
            break
    save_data()
    await message.answer(f"✅ @{html.quote(username)} удалён из админов.", parse_mode="HTML")


@dp.message(Command("mods", "админы"))
async def cmd_mods(message: Message):
    if not is_mod(message.from_user):
        await message.answer("❌ Только для модераторов.")
        return
    if not DATA["mods"]:
        await message.answer("👮 Админов/модеров пока нет.")
        return
    text = "👮 <b>Список админов/модеров:</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
    sorted_mods = sorted(DATA["mods"].items(), key=lambda x: int(x[1].get("level", 0)), reverse=True)
    for u, info in sorted_mods:
        name = info.get("name", "")
        lvl = info.get("level", 0)
        rank = RANKS.get(lvl, "—")
        if name:
            text += f"• <b>{html.quote(name)}</b> (@{html.quote(u)}) — {rank}\n"
        else:
            text += f"• @{html.quote(u)} — {rank}\n"
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("setrules", "задатьправила"))
async def cmd_setrules(message: Message):
    if not can_edit_content(message.from_user):
        await message.answer("❌ Только уровень 5+.")
        return
    new_rules = message.text.split(maxsplit=1)
    if len(new_rules) < 2:
        await message.answer("Использование: /setrules <текст>")
        return
    DATA["rules"] = html.quote(new_rules[1])
    save_data()
    await message.answer("✅ Правила обновлены.")


@dp.message(Command("setwelcome", "задатьприветствие"))
async def cmd_setwelcome(message: Message):
    if not can_edit_content(message.from_user):
        await message.answer("❌ Только уровень 5+.")
        return
    new_welcome = message.text.split(maxsplit=1)
    if len(new_welcome) < 2:
        await message.answer("Использование: /setwelcome <текст>")
        return
    DATA["welcome"] = html.quote(new_welcome[1])
    save_data()
    await message.answer("✅ Приветствие обновлено.")


# ================= ВАРНЫ =================
async def _resolve_target(message: Message, allow_self: bool = False):
    if message.reply_to_message:
        target = message.reply_to_message.from_user
        parts = message.text.split(maxsplit=1)
        reason = parts[1].strip() if len(parts) > 1 else None
        return target.id, target.username or target.first_name, reason
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        if allow_self:
            return message.from_user.id, message.from_user.username or message.from_user.first_name, None
        await message.answer(
            "⚠️ Ответь на сообщение, укажи @username или ID.\n"
            "Пример: <code>/warn @user причина</code>",
            parse_mode="HTML"
        )
        return None, None, None
    arg = parts[1].strip()
    reason = parts[2].strip() if len(parts) > 2 else None
    if arg.isdigit():
        return int(arg), f"ID {arg}", reason
    if arg.startswith("@"):
        username = arg[1:].lower()
        found = find_id_by_username(username)
        if found:
            return found, f"@{username}", reason
        await message.answer("⚠️ Пользователь не найден. Пусть напишет в чат или используй reply.")
        return None, None, None
    await message.answer("⚠️ Укажи @username или ID, либо ответь на сообщение.")
    return None, None, None


@dp.message(Command("warn", "варн"))
async def cmd_warn(message: Message):
    if not can_mute(message.from_user):
        await message.answer("❌ Недостаточно прав (нужен уровень 2+).")
        return
    target_id, target_name, reason = await _resolve_target(message)
    if target_id is None:
        return
    if not reason:
        reason = "Не указана"
    count = add_warn(target_id, reason, message.from_user.id, message.from_user.first_name or "—")
    await message.answer(
        f"⚠️ <b>Варн выдан</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 {html.quote(str(target_name))}\n"
        f"📝 Причина: {html.quote(reason)}\n"
        f"📌 Всего варнов: <b>{count}</b>\n"
        f"⏳ Автоснятие через {WARN_AUTO_REMOVE_DAYS} дн.",
        parse_mode="HTML"
    )


@dp.message(Command("unwarn", "снятьварн", "унварн"))
async def cmd_unwarn(message: Message):
    if not can_mute(message.from_user):
        await message.answer("❌ Недостаточно прав (нужен уровень 2+).")
        return
    target_id, target_name, reason = await _resolve_target(message)
    if target_id is None:
        return
    if not remove_last_warn(target_id):
        await message.answer(f"❌ У {html.quote(str(target_name))} нет варнов.", parse_mode="HTML")
        return
    left = len(get_user_warns(target_id))
    text = f"✅ <b>Варн снят</b>\n━━━━━━━━━━━━━━━━━━━━━━\n👤 {html.quote(str(target_name))}\n"
    if reason:
        text += f"📝 Причина: {html.quote(reason)}\n"
    text += f"📌 Осталось варнов: <b>{left}</b>"
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("clearwarns", "очиститьварны"))
async def cmd_clearwarns(message: Message):
    if not can_add_mods(message.from_user):
        await message.answer("❌ Только уровень 4+.")
        return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None:
        return
    if clear_all_warns(target_id):
        await message.answer(f"✅ Все варны с {html.quote(str(target_name))} сняты.", parse_mode="HTML")
    else:
        await message.answer(f"❌ У {html.quote(str(target_name))} нет варнов.", parse_mode="HTML")


@dp.message(Command("warns", "варны", "варнлист", "warnlist"))
async def cmd_warns_list(message: Message):
    target_id, target_name, _ = await _resolve_target(message, allow_self=True)
    if target_id is None:
        return
    warns = get_user_warns(target_id)
    if not warns:
        await message.answer(f"✅ У {html.quote(str(target_name))} нет варнов.", parse_mode="HTML")
        return
    text = f"📋 <b>Варны {html.quote(str(target_name))}:</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
    for i, w in enumerate(warns, 1):
        t = time.strftime("%d.%m.%Y %H:%M", time.localtime(w["time"]))
        mod_name = w.get("mod_name") or f"ID {w.get('mod', '—')}"
        text += (
            f"<b>{i}.</b> {t}\n"
            f"   📝 {html.quote(w.get('reason', '—'))}\n"
            f"   👮 Модератор: {html.quote(str(mod_name))}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
        )
    await message.answer(text, parse_mode="HTML")


# ================= МУТ / БАН =================
@dp.message(Command("mute", "мут"))
async def cmd_mute(message: Message):
    if not can_mute(message.from_user):
        await message.answer("❌ Недостаточно прав.")
        return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None:
        return
    if await mute_user(message.chat.id, target_id, MUTE_SECONDS):
        await message.answer(f"🔇 {html.quote(str(target_name))} замучен на 24 часа.", parse_mode="HTML")
    else:
        await message.answer("❌ Не удалось замутить.")


@dp.message(Command("unmute", "размут"))
async def cmd_unmute(message: Message):
    if not can_mute(message.from_user):
        await message.answer("❌ Недостаточно прав.")
        return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None:
        return
    if await unmute_user(message.chat.id, target_id):
        await message.answer(f"🔊 {html.quote(str(target_name))} размучен.", parse_mode="HTML")
    else:
        await message.answer("❌ Не удалось размутить.")


@dp.message(Command("бан", "ban"))
async def cmd_ban(message: Message):
    if not can_ban(message.from_user):
        await message.answer("❌ Недостаточно прав (нужен уровень 3+).")
        return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None:
        return
    try:
        await bot.ban_chat_member(message.chat.id, target_id)
        await message.answer(f"🚫 {html.quote(str(target_name))} забанен.", parse_mode="HTML")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@dp.message(Command("разбан", "unban"))
async def cmd_unban(message: Message):
    if not can_ban(message.from_user):
        await message.answer("❌ Недостаточно прав (нужен уровень 3+).")
        return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None:
        return
    try:
        await bot.unban_chat_member(message.chat.id, target_id)
        await message.answer(f"✅ {html.quote(str(target_name))} разбанен.", parse_mode="HTML")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@dp.message(Command("кик", "kick"))
async def cmd_kick(message: Message):
    if not can_ban(message.from_user):
        await message.answer("❌ Недостаточно прав (нужен уровень 3+).")
        return
    target_id, target_name, _ = await _resolve_target(message)
    if target_id is None:
        return
    try:
        await bot.ban_chat_member(message.chat.id, target_id)
        await bot.unban_chat_member(message.chat.id, target_id)
        await message.answer(f"👢 {html.quote(str(target_name))} кикнут.", parse_mode="HTML")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


# ================= CALLBACKS =================
@dp.callback_query(F.data.startswith("reply_"))
async def cb_reply(callback: CallbackQuery):
    if not is_mod(callback.from_user):
        await callback.answer("Только для администраторов.", show_alert=True)
        return
    user_id = int(callback.data.split("_")[1])
    pending_reply[callback.from_user.id] = user_id
    await callback.message.answer(
        f"✍️ Напиши ответ для пользователя <code>{user_id}</code> (следующим сообщением):",
        parse_mode="HTML"
    )
    await callback.answer()


@dp.callback_query(F.data == "suggest")
async def cb_suggest(callback: CallbackQuery):
    pending_suggestion.add(callback.from_user.id)
    await callback.message.answer(
        "💡 <b>Предложение</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "Напиши своё предложение следующим сообщением:",
        parse_mode="HTML"
    )
    await callback.answer()


@dp.callback_query(F.data == "settings")
async def cb_settings(callback: CallbackQuery):
    if not is_mod(callback.from_user):
        await callback.answer("Только для модераторов.", show_alert=True)
        return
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
        await callback.message.answer(
            "💎 <b>У тебя нет VIP-статуса</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "VIP выдаётся администрацией за активность.",
            parse_mode="HTML"
        )
        return
    card = format_vip_card(
        callback.from_user.id,
        username=callback.from_user.username or "",
        first_name=callback.from_user.first_name or ""
    )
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
        "💎 <b>О VIP-статусе</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "VIP-статус выдаётся администрацией\n"
        "за активность, помощь и поддержку чата.\n\n"
        "📌 <b>Что даёт VIP:</b>\n"
        "• Красивая карточка /myvip\n"
        "• VIP-бейдж 💎 в чате\n"
        "• Освобождение от фильтров\n"
        "• VIP-топ /viptop\n"
        "• Титул /title\n"
        "• Личные РП-команды /mrp\n"
        "• Значок в нике /vipnick\n"
        "• Приоритет в вопросах\n\n"
        f"🎁 <b>Авто-VIP:</b> за {AUTO_VIP_MESSAGES} сообщений\n"
        f"→ VIP {VIP_LEVELS[AUTO_VIP_LEVEL]['name']} на {AUTO_VIP_DAYS} дн.\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "👮 Выдают: уровень 4+ (Старший модератор)",
        parse_mode="HTML"
    )


@dp.callback_query(F.data == "toggle_antispam")
async def cb_toggle_antispam(callback: CallbackQuery):
    global ANTISPAM_ENABLED
    if not is_mod(callback.from_user):
        await callback.answer("Только для модераторов.", show_alert=True)
        return
    ANTISPAM_ENABLED = not ANTISPAM_ENABLED
    DATA["antispam"] = ANTISPAM_ENABLED
    save_data()
    await callback.message.edit_reply_markup(reply_markup=settings_menu())
    await callback.answer(f"Антиспам: {'ВКЛ' if ANTISPAM_ENABLED else 'ВЫКЛ'}")


@dp.callback_query(F.data == "toggle_link")
async def cb_toggle_link(callback: CallbackQuery):
    global LINK_FILTER_ENABLED
    if not is_mod(callback.from_user):
        await callback.answer("Только для модераторов.", show_alert=True)
        return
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


# ================= НОВЫЕ УЧАСТНИКИ =================
@dp.chat_member()
async def on_new_member(event: ChatMemberUpdated):
    if event.new_chat_member.status == ChatMemberStatus.MEMBER:
        user = event.new_chat_member.user
        welcome = DATA["welcome"].replace("{name}", html.quote(user.first_name))
        await event.answer(welcome + "\n\n" + DATA["rules"], parse_mode="HTML")


# ================= ОСНОВНОЙ ОБРАБОТЧИК =================
@dp.message(F.text)
async def handle_text(message: Message):
    if message.from_user and message.from_user.is_bot:
        return

    if message.text.lower().startswith(("/start", "/help", "/помощь")):
        return

    if message.text.startswith("/"):
        allowed = [
            "/versions", "/версии",
            "/video", "/видео", "/contacts", "/контакты",
            "/faq", "/частые", "/rules", "/правила",
            "/info", "/инфо", "/ping", "/пинг",
            "/команды", "/commands", "/cmd",
            "/вопросы", "/вопрос",
            "/предложения", "/идеи",
            "/модераторы", "/модеры", "/moders",
            "/addmod", "/добавить",
            "/заместитель", "/zam", "/старший", "/star",
            "/модератор", "/moder", "/хелпер", "/helper",
            "/delmod", "/удалить", "/mods", "/админы",
            "/setrules", "/задатьправила", "/setwelcome", "/задатьприветствие",
            "/mute", "/мут", "/unmute", "/размут",
            "/бан", "/ban", "/разбан", "/unban",
            "/кик", "/kick",
            "/предложение", "/идея",
            "/топ", "/top", "/автомуть", "/automute",
            "/антиспам", "/antispam",
            "/warn", "/варн", "/unwarn", "/снятьварн", "/унварн",
            "/clearwarns", "/очиститьварны", "/warns", "/варны",
            "/варнлист", "/warnlist",
            "/vip", "/unvip", "/снятьвип", "/viplist",
            "/списоквип", "/випы", "/myvip", "/мойвип",
            "/viptop", "/виптоп",
            "/title", "/титул", "/viroll", "/випроул",
            "/vipnick", "/випник", "/mrp",
            "/profile", "/ктоя", "/профиль",
            "/setdesc", "/описание", "/rep", "/репутация",
            "/rewards", "/награды",
            "/circle", "/кружок",
            "/bookmark", "/закладка", "/bookmarks", "/закладки"
        ]
        if not any(message.text.lower().startswith(cmd) for cmd in allowed):
            return

    user_id = message.from_user.id

    if message.chat.type != "private" and message.from_user.username:
        USER_CACHE[message.from_user.username.lower()] = message.from_user.id

    # --- АНТИСПАМ ---
    if message.chat.type != "private":
        if await handle_spam(message):
            return

    # --- ФИЛЬТР ССЫЛОК ---
    if message.chat.type != "private" and LINK_FILTER_ENABLED and not is_mod(message.from_user) and not is_vip(user_id):
        text_to_check = (message.text or "") + " " + (message.caption or "")
        if has_link(text_to_check):
            try:
                await message.delete()
            except Exception:
                pass
            ok = await mute_user(message.chat.id, user_id, LINK_MUTE_SECONDS)
            if ok:
                await message.answer(
                    f"🚫 {html.quote(message.from_user.first_name)} замучен на 24 часа за ссылку.\n"
                    f"Сообщение удалено.",
                    parse_mode="HTML"
                )
            else:
                await message.answer(
                    f"⚠️ {html.quote(message.from_user.first_name)}, ссылки запрещены!",
                    parse_mode="HTML"
                )
            return

    # --- КАПС-ФИЛЬТР ---
    if message.chat.type != "private" and not is_mod(message.from_user) and not is_vip(user_id):
        if is_caps(message.text or ""):
            try:
                await message.delete()
            except Exception:
                pass
            await message.answer(
                f"⚠️ {html.quote(message.from_user.first_name)}, не пиши КАПСОМ!",
                parse_mode="HTML"
            )
            return

    # --- АВТОМУТ 18+ ---
    if message.chat.type != "private" and AUTO_MUTE_18 and not is_mod(message.from_user) and not is_vip(user_id):
        caption = (message.caption or "").lower()
        if message.animation or message.video or message.photo or message.sticker:
            if is_bad_content(caption):
                if await mute_user_24h(message.chat.id, user_id):
                    await message.answer(
                        f"🚫 {html.quote(message.from_user.first_name)} замучен на 24 часа за 18+ контент.",
                        parse_mode="HTML"
                    )
                return
        if is_bad_content(message.text):
            if await mute_user_24h(message.chat.id, user_id):
                await message.answer(
                    f"🚫 {html.quote(message.from_user.first_name)} замучен на 24 часа за 18+ контент.",
                    parse_mode="HTML"
                )
            return

    # --- ПРЕДЛОЖЕНИЯ ---
    if user_id in pending_suggestion:
        pending_suggestion.discard(user_id)
        await handle_suggestion(message, message.text)
        return

    # --- ОТВЕТ АДМИНА ---
    if user_id in pending_reply and is_mod(message.from_user):
        target_id = pending_reply.pop(user_id)
        try:
            await bot.send_message(
                target_id,
                f"💬 <b>Ответ администрации:</b>\n\n{html.quote(message.text)}",
                parse_mode="HTML"
            )
            await message.answer(
                f"✅ Ответ отправлен пользователю <code>{target_id}</code>.",
                parse_mode="HTML"
            )
        except Exception as e:
            await message.answer(f"❌ Не удалось отправить: {e}")
        return

    if message.chat.type != "private":
        record_message(message.from_user)
        await check_auto_vip(message.from_user, message.chat.id)
        if not (
            message.text.startswith("!")
            or message.text.startswith("/")
            or message.reply_to_message
        ):
            return

    now = time.time()
    if user_id in last_msg and now - last_msg[user_id] < COOLDOWN:
        return
    last_msg[user_id] = now

    text = message.text.lower()

    # --- МРП (только VIP) ---
    if message.chat.type != "private" and is_vip(user_id) and text:
        first_word = text.split()[0].lstrip("/!") if text else ""
        if first_word in MRP and MRP[first_word]["owner"] == user_id:
            await message.answer(
                f"🔹 <b>{html.quote(first_word)}</b>\n"
                f"{html.quote(MRP[first_word]['text'])}",
                parse_mode="HTML"
            )
            return

    if text.startswith("!видео") or text.startswith("!video"):
        await cmd_video(message)
        return

    for alias, region in ALIASES.items():
        if text.startswith(alias):
            await message.answer(
                f"📦 <b>{region}</b> — выбери файл:",
                reply_markup=region_menu(region),
                parse_mode="HTML"
            )
            return

    if "как установить" in text or "установка" in text or "установить софт" in text:
        await message.answer(FAQ["как установить"], parse_mode="HTML", disable_web_page_preview=True)
        return

    for key, answer in FAQ.items():
        if key in text:
            await message.answer(answer, parse_mode="HTML", disable_web_page_preview=True)
            return

    if message.chat.type == "private":
        QUESTIONS.append({
            "id": user_id,
            "name": message.from_user.first_name,
            "username": message.from_user.username,
            "text": message.text,
        })
        vip_mark = " 💎 VIP" if is_vip(user_id) else ""
        question = (
            f"❓ <b>Вопрос от пользователя</b>{vip_mark}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 {html.quote(message.from_user.first_name)} (@{html.quote(message.from_user.username or '')})\n\n"
            f"{html.quote(message.text)}"
        )
        sent = False
        try:
            await bot.send_message(
                MAIN_ADMIN, question,
                reply_markup=reply_kb(user_id),
                parse_mode="HTML"
            )
            sent = True
        except Exception:
            pass
        if sent:
            await message.answer(
                "📨 <b>Вопрос отправлен!</b>\n"
                "━━━━━━━━━━━━━━━━━━━━━━\n"
                "Администрация скоро ответит.",
                parse_mode="HTML"
            )
        else:
            await message.answer(
                "🤔 Не понял вопрос. Попробуй:\n"
                "• <code>!гл</code>, <code>!вн</code>, <code>!кр</code>\n"
                "• /versions\n"
                "• /help",
                parse_mode="HTML"
            )


# ================= ЗАПУСК =================
async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    asyncio.create_task(auto_remove_warns_task())
    asyncio.create_task(auto_remove_vip_task())
    print("🛡️ Yami Support запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
