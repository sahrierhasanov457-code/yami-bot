import asyncio
import time
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message, InlineKeyboardMarkup, InlineKeyboardButton
)

# ================= НАСТРОЙКИ =================
BOT_TOKEN = "9133950532:AAEJhUsYSTJMHBNoQhgkftKc-fQNFodf3SI"
BOT_USERNAME = "YamiHelperRuBot"  # ← замени на свой username без @

# ID админов/модераторов (узнать через @userinfobot)
ADMINS = [123456789]  # ← замени на свои ID, например [111111111, 222222222]

CHANNEL = "https://t.me/pubgmobileapkobbofficial"
CHAT = "https://t.me/+tAXgewTlgRQ5MWQy"
TUTORIALS = "https://t.me/+Whd60yxMt2IwN2My"
PRIVATE_SOFT = "https://t.me/+ccZ9dbiyxl40NWFi"
OWNER = "https://t.me/yami_owner"
MANAGER = "https://t.me/TTBUBLIKI"

# ================= ФАЙЛЫ (APK / OBB) =================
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

# ================= БЫСТРЫЕ КОМАНДЫ =================
ALIASES = {
    "!гл": "GL",
    "!gl": "GL",
    "!глобал": "GL",
    "!вн": "VN",
    "!vn": "VN",
    "!вьетнам": "VN",
    "!кр": "KR",
    "!kr": "KR",
    "!корея": "KR",
    "!лайт": "LIGHT",
    "!light": "LIGHT",
    "!тв": "TW",
    "!tw": "TW",
    "!тайвань": "TW",
}

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

last_msg = {}
COOLDOWN = 2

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

# ================= БАЗА ВОПРОСОВ =================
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
    "софт": "🎮 Приватный софт: " + PRIVATE_SOFT,
    "читы": "🎮 Приватный софт: " + PRIVATE_SOFT,
    "обб": "📦 OBB-файлы есть в постах с версиями. Например, KR: <code>!кр</code>",
    "апк": "📦 APK-файлы есть в постах с версиями. Напиши <code>!гл</code>, <code>!вн</code>, <code>!кр</code>, <code>!лайт</code>, <code>!тв</code>",
    "пку": "📱 PUBG KR (Корея/Япония) — напиши <code>!кр</code>",
    "корея": "🇰🇷 KR — напиши <code>!кр</code>",
    "вьетнам": "🇻🇳 VN — напиши <code>!вн</code>",
    "глобал": "🌎 GL — напиши <code>!гл</code>",
    "лайт": "🌍 LIGHT — напиши <code>!лайт</code>",
    "тайвань": "🌏 TW — напиши <code>!тв</code>",
}

# ================= КОМАНДЫ =================
@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        f"👋 Привет, <b>{message.from_user.first_name}</b>!\n\n"
        "Я помощник канала <b>PUBG APK OBB</b>.\n"
        "Пиши вопрос или выбирай раздел 👇",
        reply_markup=main_menu(),
        parse_mode="HTML"
    )

@dp.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "❓ <b>Команды:</b>\n"
        "/start — меню\n"
        "/versions — все APK и OBB\n"
        "/contacts — контакты\n"
        "/faq — частые вопросы\n"
        "/rules — правила\n"
        "/info — о боте\n"
        "/ping — проверка\n\n"
        "Быстрый поиск: <code>!гл</code>, <code>!вн</code>, <code>!кр</code>, <code>!лайт</code>, <code>!тв</code>",
        reply_markup=main_menu(),
        parse_mode="HTML"
    )

@dp.message(Command("versions"))
async def cmd_versions(message: Message):
    await message.answer(
        "📱 <b>Выбери версию PUBG (APK и OBB):</b>",
        reply_markup=versions_menu(),
        parse_mode="HTML"
    )

@dp.message(Command("contacts"))
async def cmd_contacts(message: Message):
    await message.answer(
        "👑 Владелец: @yami_owner\n"
        "🛡️ Менеджер: @TTBUBLIKI\n"
        "💬 Чат: " + CHAT,
        reply_markup=main_menu()
    )

@dp.message(Command("faq"))
async def cmd_faq(message: Message):
    await message.answer(
        "❓ <b>Частые вопросы:</b>\n"
        "• как установить\n• где скачать\n• не работает\n"
        "• приватный софт\n• туториалы\n• реклама\n• бан",
        parse_mode="HTML"
    )

@dp.message(Command("rules"))
async def cmd_rules(message: Message):
    await message.answer(
        "📜 <b>Правила канала:</b>\n"
        "1. Без спама и рекламы\n"
        "2. Без оскорблений\n"
        "3. Вопросы — в чат\n"
        "4. Ссылки только по делу\n\n"
        "Нарушение = бан."
    )

@dp.message(Command("info"))
async def cmd_info(message: Message):
    await message.answer(
        "🤖 <b>О боте</b>\n\n"
        "Я — помощник канала <b>PUBG APK OBB</b>.\n"
        "Помогаю найти APK и OBB для разных регионов PUBG.\n\n"
        "📢 Канал: " + CHANNEL,
        reply_markup=main_menu(),
        parse_mode="HTML"
    )

@dp.message(Command("ping"))
async def cmd_ping(message: Message):
    await message.answer("🏓 Pong! Бот работает.")

# ================= ТЕКСТ =================
@dp.message(F.text)
async def handle_text(message: Message):
    # 1. Игнорируем сообщения от других ботов
    if message.from_user and message.from_user.is_bot:
        return

    # 2. Игнорируем команды, адресованные другим ботам
    if message.text.startswith("/") and "@" in message.text:
        if f"@{BOT_USERNAME.lower()}" not in message.text.lower():
            return

    # 3. В группах отвечаем только на !, / или reply на наши сообщения
    if message.chat.type != "private":
        if not (
            message.text.startswith("!")
            or message.text.startswith("/")
            or message.reply_to_message
        ):
            return

    user_id = message.from_user.id
    now = time.time()
    if user_id in last_msg and now - last_msg[user_id] < COOLDOWN:
        return
    last_msg[user_id] = now

    text = message.text.lower()

    # Быстрые команды
    for alias, region in ALIASES.items():
        if text.startswith(alias):
            await message.answer(
                f"📦 <b>{region}</b> — выбери файл:",
                reply_markup=region_menu(region),
                parse_mode="HTML"
            )
            return

    # FAQ
    for key, answer in FAQ.items():
        if key in text:
            await message.answer(answer, parse_mode="HTML", disable_web_page_preview=True)
            return

    # Всё остальное — только в личке пересылаем админам
    if message.chat.type == "private":
        question = (
            f"❓ <b>Вопрос от пользователя</b>\n"
            f"👤 {message.from_user.first_name} (@{message.from_user.username})\n"
            f"🆔 <code>{message.from_user.id}</code>\n\n"
            f"{message.text}"
        )
        sent = False
        for admin_id in ADMINS:
            try:
                await bot.send_message(admin_id, question, parse_mode="HTML")
                sent = True
            except Exception:
                pass

        if sent:
            await message.answer(
                "📨 Вопрос отправлен администрации. Скоро ответят!",
                reply_markup=main_menu()
            )
        else:
            await message.answer(
                "🤔 Не понял вопрос. Попробуй:\n"
                "• <code>!гл</code>, <code>!вн</code>, <code>!кр</code>\n"
                "• /versions\n"
                "• /help",
                reply_markup=main_menu(),
                parse_mode="HTML"
            )

# ================= ЗАПУСК =================
async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
