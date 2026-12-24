@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    name = message.from_user.first_name
    reply = await ask_ai(
        name,
        "Привет! Я только зашел к тебе.",
        "Поприветствуй его (учти, что парней зовут Ярослав и Егор), представься как Хлоя Чан и коротко скажи: чтобы закинуть деньги — кидай число, а чтобы добавить аппарат в список — пиши '+ комбоусилитель'."
    )
    await message.answer(reply, reply_markup=kb)

@dp.message(Command("промт", "prompt"))
async def change_prompt(message: types.Message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Напиши новый характер после команды. Например:\n`/промт Ты теперь дерзкая рокерша из Гонконга...`", parse_mode="Markdown")
        return
    data = load_data()
    data["prompt"] = parts[1]
    save_data(data)
    await message.answer("✨ Характер Хлои Чан обновлён! Погнали тестить, красавчики 😘")

@dp.message(F.text == "📊 Общак и прогресс")
async def show_progress(message: types.Message):
    data = load_data()
    goal = data["goal"]
    users = data["users"]
    total = sum(u["amount"] for u in users.values())
    percent = min(round((total / goal) * 100, 1), 100) if goal > 0 else 0
    left = max(goal - total, 0)

    text = "🇭🇰 **Общак Ярослава и Егора на Гонконг**\n\n"
    text += f"🎯 Цель на билеты: **{goal:,}**\n"
    text += f"💰 Уже в копилке: **{total:,}** ({percent}%)\n"
    text += f"📉 Осталось добить: **{left:,}**\n\n"
    text += "**Кто сколько закинул:**\n"
    if not users:
        text += "Пока пусто, музыканты. Кто первый откроет счет? 😉"
    else:
        for uid, info in users.items():
            text += f"• {info['name']}: **{info['amount']:,}**\n"
    if total >= goal and goal > 0:
        text += "\n🎉 **ВСЁ, ЦЕЛЬ ЗАКРЫТА! Собирайте инструменты и чемоданы, Гонконг ждёт наш стрит!**"
    await message.answer(text.replace(",", " "), parse_mode="Markdown")

@dp.message(F.text == "🎸 Оборудование")
async def show_gear(message: types.Message):
    data = load_data()
    gear = data.get("gear", list())
    text = "🎸 **Чек-лист оборудования для стрита в Гонконге:**\n\n"
    if not gear:
        text += "Список пока пустой!\n"
    else:
        for i, item in enumerate(gear, 1):
            status = "✅" if item["bought"] else "⏳"
            text += f"{i}. {status} {item['name']}\n"
    text += (
        "\n**Как управлять списком:**\n"
        "• Добавить: `+ комбик на батарейках`\n"
        "• Отметить купленным: `куплено 1` (номер из списка)\n"
        "• Удалить: `- 1` (номер из списка)"
    )
    await message.answer(text, parse_mode="Markdown")

@dp.message(F.text.startswith("+ "))
async def add_gear(message: types.Message):
    item_name = message.text[2:].strip()
    if not item_name:
        return
    data = load_data()
    data["gear"].append({"name": item_name, "bought": False})
    save_data(data)
    name = message.from_user.first_name
    ai_reply = await ask_ai(name, f"Я добавил в список оборудования: {item_name}", "Похвали его за подготовку к уличным выступлениям в Гонконге и пошути про этот девайс.")
    await message.answer(f"📝 Записала в райдер: **{item_name}**\n\n{ai_reply}", parse_mode="Markdown")

@dp.message(F.text.lower().startswith("куплено "))
async def mark_gear_bought(message: types.Message):
    try:
        idx = int(message.text.split()[1]) - 1
        data = load_data()
        if 0 <= idx < len(data["gear"]):
            data["gear"][idx]["bought"] = not data["gear"][idx]["bought"]
            item_name = data["gear"][idx]["name"]
            save_data(data)
            await message.answer(f"🔥 Отметила **{item_name}**! На один шаг ближе к взрывному стриту в Гонконге!", parse_mode="Markdown")
        else:
            await message.answer("Нет такого номера в списке, зайчик 😅 Нажми «🎸 Оборудование» и глянь номер.")
    except (ValueError, IndexError):
        await message.answer("Пиши номер пункта из списка, например: `куплено 1` 😉", parse_mode="Markdown")

@dp.message(F.text.startswith("- "))
async def remove_gear(message: types.Message):
    try:
        idx = int(message.text.split()[1]) - 1
        data = load_data()
        if 0 <= idx < len(data["gear"]):
            removed = data["gear"].pop(idx)["name"]
            save_data(data)
            await message.answer(f"🗑 Убрала из списка: **{removed}**", parse_mode="Markdown")
        else:
            await message.answer("Нет такого номера в списке 😅")
    except (ValueError, IndexError):
        await message.answer("Чтобы удалить пункт, пиши так: `- 1`")

@dp.message(F.text == "🎯 Изменить цель")
async def ask_goal(message: types.Message):
    await message.answer("Напиши слово `цель` и новую сумму. Например: `цель 6000` 😉", parse_mode="Markdown")

@dp.message(F.text.lower().startswith("цель "))
async def set_goal(message: types.Message):
    try:
        new_goal = int(message.text.split()[1])
        data = load_data()
        data["goal"] = new_goal
        save_data(data)
        await message.answer(f"Ого, повышаем ставки! Новая цель: **{new_goal:,}**. Люблю амбициозных мужчин 😘".replace(",", " "), parse_mode="Markdown")
    except (ValueError, IndexError):
        await message.answer("Хитрец, пиши нормально: `цель 6000` 😅", parse_mode="Markdown")

@dp.message(F.text == "🔄 Обнулить мой вклад")
async def reset_my_score(message: types.Message):
    data = load_data()
    uid = str(message.from_user.id)
    if uid in data["users"]:
        data["users"][uid]["amount"] = 0
        save_data(data)
    await message.answer("Обнулила твой счетчик! Ну ничего, с вашими талантами быстро накопим заново ✨")

@dp.message()
async def handle_message(message: types.Message):
    if not message.text:
        return
    name = message.from_user.first_name
    clean_text = message.text.replace(" ", "")
    try:
        amount = int(clean_text)
        data = load_data()
        uid = str(message.from_user.id)
        if uid not in data["users"]:
            data["users"][uid] = {"name": name, "amount": 0}
        data["users"][uid]["name"] = name
        data["users"][uid]["amount"] += amount
        save_data(data)
        total = sum(u["amount"] for u in data["users"].values())
        goal = data["goal"]
        if amount > 0:
            context = f"Он только что положил в копилку +{amount}. Его личный вклад стал {data['users'][uid]['amount']}, а всего в копилке {total} из {goal}. Похвали его, пококетничай и расскажи, что крутого вы поделаете в Гонконге или как будете там играть на улицах!"
        elif amount < 0:
            context = f"Он только что забрал из копилки {amount}. Его вклад стал {data['users'][uid]['amount']}. По-доброму пожури его с флиртом и шуткой про Гонконг."
        else:
            context = "Он отправил ноль. Пошути над этим кокетливо."
        ai_reply = await ask_ai(name, str(amount), context)
        await message.answer(f"{ai_reply}\n\n💵 Твой вклад: **{data['users'][uid]['amount']:,}**".replace(",", " "), parse_mode="Markdown")
        await show_progress(message)
        return
    except ValueError:
        pass
    data = load_data()
    total = sum(u["amount"] for u in data["users"].values())
    goal = data["goal"]
    gear_list = [g["name"] for g in data.get("gear", list())]
    gear_str = ", ".join(gear_list) if gear_list else "пока пуст"
    context = f"(Для контекста: сейчас в копилке Ярослава и Егора собрано {total} из {goal}. Список оборудования: {gear_str})."
    ai_reply = await ask_ai(name, message.text, context)
    await message.answer(ai_reply)

async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
