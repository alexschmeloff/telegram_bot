# bot.py

import os
import asyncio
from aiogram import Bot, Dispatcher, types
from create_model import create_model
from sql_generator import sql_generator
from load_model_keys import load_model_keys
from create_db_and_add_data_to_db import create_db_and_add_data_to_db
from run_sql import run_sql
from decimal import Decimal

import sys
sys.stdout.reconfigure(encoding='utf-8')


# Токен бота Telegram
with open ("bot_token.txt", "r") as bot_token_file:
    BOT_TOKEN = bot_token_file.readline()

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message()
async def handle_message(message: types.Message):
    user_text = message.text

    # Лог входящего сообщения
    print(f"[BOT] Incoming message from {message.from_user.id} ({message.from_user.username}): {user_text}")

    # Генерация SQL (в отдельном потоке с таймаутом, чтобы избежать зависания при проблемах с OpenAI)
    try:
        sql = await asyncio.wait_for(asyncio.to_thread(sql_generator, user_text, used_model, client, model_name, DB_SCHEMA), timeout=15)
    except asyncio.TimeoutError:
        print("[BOT] Timeout while generating SQL")
        await message.answer("❌ Генерация SQL заняла слишком много времени. Попробуйте позже.")
        return
    except Exception as e:
        # логируем и уведомляем пользователя
        print(f"[BOT] Error generating SQL for message: {e}")
        await message.answer("❌ Не удалось сгенерировать ответ для вашего вопроса. Попробуйте переформулировать вопрос или попробуйте позже.")
        return

    # Выполнение
    try:
        results = run_sql(sql)
    except Exception as e:
        await message.answer(f"❌ Задайте вопрос иначе, пожалуйста.")
        return

    # Формирование ответа — возвращаем ровно одно число или просим переформулировать
    if not results:
        await message.answer("⚠️ Я не могу выразить ответ одним числом. Задайте вопрос иначе, пожалуйста.")
        return

    # Сбор всех числовых значений из результата
    numeric_values = []
    for row in results:
        for v in row.values():
            if isinstance(v, (int, float, Decimal)) and not isinstance(v, bool):
                numeric_values.append(v)

    # Если ровно одно числовое значение — отправляем его
    if len(numeric_values) == 1:
        await message.answer(str(numeric_values[0]))
        print(f"Ответ: {str(numeric_values[0])}")
        return

    # Иногда результат — один ряд с одним полем, но тип может быть строкой, приводимой к числу
    if len(results) == 1 and len(results[0]) == 1:
        sole = list(results[0].values())[0]
        if isinstance(sole, str):
            maybe = sole.replace(',', '').strip()
            if maybe.isdigit():
                await message.answer(str(int(maybe)))
                print(f"Ответ: {str(int(maybe))}")
                return
            try:
                f = float(maybe)
                await message.answer(str(f))
                print(f"Ответ: {str(f)}")
                return
            except Exception:
                pass

    # Если нет чисел или их больше одного — просим переформулировать
    if len(numeric_values) == 0:
        await message.answer("Задайте такой вопрос, чтобы в ответе получить одно число")
    else:
        await message.answer("Задайте такой вопрос, чтобы в ответе получить одно число")

async def main():
    print("🤖 Бот запущен и ждёт сообщения...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    print("✅ Начало работы с базой (создание таблиц и добавление записей)...")
    create_db_and_add_data_to_db()
    print("✅ Конец работы с базой.\n")

    keys = load_model_keys("models_keys.txt")
    if keys.get("GROQ"):
        used_model = "GROQ"
        api_key = keys.get("GROQ")
    elif keys.get("OPENAI"):
        used_model = "OPENAI"
        api_key = keys.get("OPENAI")
    elif keys.get("GEMINI"):
        used_model = "GEMINI"
        api_key = keys.get("GEMINI")
    else:
        raise RuntimeError("Нет ни одного API-ключа")

    client, model_name, DB_SCHEMA = create_model(used_model, api_key)
    asyncio.run(main())
