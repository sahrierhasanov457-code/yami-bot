
import os
import logging
import html

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    Update, Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardRemove
)
from supabase import create_client

# ============ НАСТРОЙКИ ============
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS = {6651162202}
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

CHANNELS = [
    {
        "invite_link": "https://t.me/+xsi1XVDuzFk5NmI6",
        "chat_id": -1002302737947,
        "title": "Yami | Config",
    },
    {
        "invite_link": "https://t.me/+4rrCTX72i-RhZTVi",
        "chat_id": -1005981948562,
        "title": "Резервный канал Yami",
    },
]

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


# ============ БАЗА ============
def save_user(user):
    supabase.table("users").upsert({
        "user_id": user.id,
        "username": user.username,
        "first_name": user.first_name,
    }).execute()


def set_subscribed(user_id, value):
    supabase.table("users").update({"subscribed": value}).eq("user_id", user_id).execute()


def set_accepted(user_id, value):
    supabase.table("users").update({"accepted": value}).eq("user_id", user_id).execute()


def set_accepted_notified(user_id, value):
    supabase.table("users").update({"accepted_notified": value}).eq("user_id", user_id).execute()


def is_accepted_notified(user_id):
    res = supabase.table("users").select("accepted_notified").eq("user_id", user_id).execute()
    return bool(res.data and res.data[0]["accepted_notified"])


# ============ ПРОВЕРКА ПОДПИСКИ ============
async def check_subscriptions(user_id: int):
    not_subscribed = []
    errors = {}
    for ch in CHANNELS:
        try:
            member = await bot.get_chat_member(ch["chat_id"], user_id)
            if member.status not in ("member", "administrator", "creator"):
                not_subscribed.append(ch)
        except Exception as e:
            logging.warning(f"Не удалось проверить {ch['title']}: {e}")
            errors[ch["title"]] = str(e)
            not_subscribed.append(ch)
    return not_subscribed, errors


def channels_keyboard(channels):
    kb = []
    for ch in channels:
        kb.append([InlineKeyboardButton(text=f"📢 {ch['title']}", url=ch["invite_link"])])
    kb.append([InlineKeyboardButton(text="✅ Я подписался", callback_data="check_sub")])
    return InlineKeyboardMarkup(inline_keyboard=kb)


# ============ УВЕДОМЛЕНИЯ ============
async def notify_admin_waiting(user, user_id):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Принят", callback_data=f"accept:{user_id}")]
    ])
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(
                admin_id,
                f"⏳ <b>Заявка</b>\n<blockquote><code>{user_id}</code> · @{user.username or '—'}\n"
                f"{html.quote(user.first_name)}</blockquote>",
                reply_markup=kb,
                parse_mode="HTML"
            )
        except Exception:
            pass


async def notify_user_accepted(user_id: int):
    if is_accepted_notified(user_id):
        return
    try:
        await bot.send_message(user_id, "✅ <b>Вы приняты администрацией канала</b>", parse_mode="HTML")
        set_accepted_notified(user_id, 1)
    except Exception:
        pass


# ============ /start ============
@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer("⏳ Проверяю…", reply_markup=ReplyKeyboardRemove())
    save_user(message.from_user)
    user_id = message.from_user.id
    not_sub, errors = await check_subscriptions(user_id)

    if not_sub:
        text = (
            "⚠️ <b>Чтобы вы были приняты в канал, вам нужно подписаться на все каналы.</b>\n"
            "<blockquote>👇 Тык тут</blockquote>\n\n"
            "📢 <b>Каналы:</b>\n" + "\n".join(f"• {ch['title']}" for ch in not_sub)
        )
        if errors:
            text += "\n\n⚠️ <b>Ошибка проверки</b>\n" + "\n".join(f"• {name}" for name in errors)
        await message.answer(text, reply_markup=channels_keyboard(not_sub), parse_mode="HTML")
        return

    set_subscribed(user_id, 1)
    await message.answer("⏳ <b>Ожидайте принятия администрацией канала</b>", parse_mode="HTML")
    await notify_admin_waiting(message.from_user, user_id)


# ============ КНОПКА «Я ПОДПИСАЛСЯ» ============
@dp.callback_query(F.data == "check_sub")
async def cb_check_sub(callback: CallbackQuery):
    user_id = callback.from_user.id
    not_sub, errors = await check_subscriptions(user_id)

    if errors:
        await callback.answer("⚠️ Ошибка проверки.", show_alert=True)
        await callback.message.answer(
            "⚠️ <b>Ошибка проверки</b>\n<blockquote>" +
            "\n".join(f"• {name}: {err}" for name, err in errors.items()) +
            "</blockquote>",
            parse_mode="HTML"
        )
        return

    if not_sub:
        await callback.answer("❌ Вы ещё не подписались на все каналы.", show_alert=True)
        await callback.message.edit_text(
            "⚠️ <b>Чтобы вы были приняты в канал, вам нужно подписаться на все каналы.</b>\n"
            "<blockquote>👇 Тык тут</blockquote>\n\n"
            "📢 <b>Каналы:</b>\n" + "\n".join(f"• {ch['title']}" for ch in not_sub),
            reply_markup=channels_keyboard(not_sub),
            parse_mode="HTML"
        )
        return

    set_subscribed(user_id, 1)
    await callback.answer("✅ Подписка подтверждена!")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer("⏳ <b>Ожидайте принятия администрацией канала</b>", parse_mode="HTML")
    await notify_admin_waiting(callback.from_user, user_id)


# ============ КНОПКА «ПРИНЯТ» ============
@dp.callback_query(F.data.startswith("accept:"))
async def cb_accept(callback: CallbackQuery):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("Только для админов.", show_alert=True)
        return
    user_id = int(callback.data.split(":")[1])
    set_accepted(user_id, 1)
    await notify_user_accepted(user_id)
    await callback.answer("✅ Уведомлён.")
    try:
        await callback.message.edit_text((callback.message.text or "") + "\n\n✅ <b>Принят</b>", parse_mode="HTML")
    except Exception:
        pass


# ============ /принять ============
@dp.message(Command("принять", "acceptall"))
async def cmd_accept_all(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Нет доступа.")
        return
    res = supabase.table("users").select("user_id").eq("subscribed", 1).eq("accepted_notified", 0).execute()
    rows = res.data or []
    if not rows:
        await message.answer("📋 Нет заявок.")
        return
    for row in rows:
        uid = row["user_id"]
        set_accepted(uid, 1)
        await notify_user_accepted(uid)
    await message.answer(f"✅ <b>Принято:</b> {len(rows)}", parse_mode="HTML")


# ============ /список заявок ============
@dp.message(Command("список_заявок", "заявки", "list_apps"))
async def cmd_list_apps(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Нет доступа.")
        return
    res = supabase.table("users").select("user_id,username,first_name").eq("subscribed", 1).eq("accepted_notified", 0).execute()
    rows = res.data or []
    if not rows:
        await message.answer("📋 Нет заявок.")
        return
    lines = [
        f"• <code>{r['user_id']}</code> · @{r['username'] or '—'} · {html.quote(str(r['first_name']))}"
        for r in rows
    ]
    await message.answer("📋 <b>Заявки</b>\n<blockquote>" + "\n".join(lines) + "</blockquote>", parse_mode="HTML")


# ============ /чекать ============
@dp.message(Command("чекать", "checkall"))
async def cmd_check_all(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Нет доступа.")
        return
    res = supabase.table("users").select("user_id").eq("subscribed", 1).eq("accepted_notified", 0).execute()
    rows = res.data or []
    if not rows:
        await message.answer("📋 Нет заявок.")
        return
    notified = waiting = 0
    for row in rows:
        uid = row["user_id"]
        in_all = True
        for ch in CHANNELS:
            try:
                member = await bot.get_chat_member(ch["chat_id"], uid)
                if member.status not in ("member", "administrator", "creator"):
                    in_all = False
                    break
            except Exception:
                in_all = False
                break
        if in_all:
            set_accepted(uid, 1)
            await notify_user_accepted(uid)
            notified += 1
        else:
            waiting += 1
    await message.answer(
        f"🔍 <b>Проверка</b>\n<blockquote>✅ Принято: <b>{notified}</b>\n⏳ Ждут: <b>{waiting}</b></blockquote>",
        parse_mode="HTML"
    )


# ============ /информация ============
@dp.message(Command("информация", "info"))
async def cmd_info(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Нет доступа.")
        return
    total = len(supabase.table("users").select("user_id").execute().data or [])
    subscribed = len(supabase.table("users").select("user_id").eq("subscribed", 1).execute().data or [])
    accepted = len(supabase.table("users").select("user_id").eq("accepted", 1).execute().data or [])
    channels_text = "\n".join(f"• {ch['title']}" for ch in CHANNELS)
    text = (
        "ℹ️ <b>Информация</b>\n"
        f"<blockquote>👥 Пользователей — <b>{total}</b>\n"
        f"✅ Подписались — <b>{subscribed}</b>\n"
        f"🎉 Приняты — <b>{accepted}</b></blockquote>\n\n"
        f"📢 <b>Каналы:</b>\n{channels_text}"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👥 Пользователи", callback_data="admin_users")]
    ])
    await message.answer(text, reply_markup=kb, parse_mode="HTML")


@dp.callback_query(F.data == "admin_users")
async def cb_admin_users(callback: CallbackQuery):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("Только для владельца.", show_alert=True)
        return
    res = supabase.table("users").select("user_id,username,first_name,subscribed,accepted").order("created_at", desc=True).limit(50).execute()
    rows = res.data or []
    if not rows:
        await callback.message.answer("👥 Пользователей пока нет.")
        await callback.answer()
        return
    lines = []
    for r in rows:
        sub = "✅" if r["subscribed"] else "⏳"
        acc = "🎉" if r["accepted"] else "—"
        lines.append(
            f"{sub}{acc} <code>{r['user_id']}</code> · @{r['username'] or '—'} · {html.quote(str(r['first_name']))}"
        )
    await callback.message.answer("👥 <b>Пользователи</b>\n<blockquote>" + "\n".join(lines) + "</blockquote>", parse_mode="HTML")
    await callback.answer()


# ============ VERCEL ENTRYPOINT ============
async def handler(request):
    try:
        data = await request.json()
        update = Update.model_validate(data)
        await dp.feed_update(bot, update)
        return {"status": 200}
    except Exception as e:
        logging.exception("Webhook error")
        return {"status": 200, "error": str(e)}
