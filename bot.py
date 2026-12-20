if message.chat.type != "private":
        record_message(message.from_user)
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

        question = (
            f"❓ <b>Вопрос от пользователя</b>\n"
            f"👤 {html.quote(message.from_user.first_name)} (@{html.quote(message.from_user.username or '')})\n\n"
            f"{html.quote(message.text)}"
        )

        sent = False
        try:
            await bot.send_message(
                MAIN_ADMIN,
                question,
                reply_markup=reply_kb(user_id),
                parse_mode="HTML"
            )
            sent = True
        except Exception:
            pass

        if sent:
            await message.answer("📨 Вопрос отправлен администрации. Скоро ответят!")
        else:
            await message.answer(
                "🤔 Не понял вопрос. Попробуй:\n"
                "• <code>!гл</code>, <code>!вн</code>, <code>!кр</code>\n"
                "• /versions\n"
                "• /help",
                parse_mode="HTML"
            )

async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    print("Бот запущен...")
    await dp.start_polling(bot)

if name == "main":
    asyncio.run(main())
