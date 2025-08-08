import os
import threading
from flask import Flask
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor

# Получаем токен и ID группы из переменных окружения
API_TOKEN = os.getenv("API_TOKEN")
GROUP_CHAT_ID = os.getenv("GROUP_CHAT_ID")

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

# HTTP-сервер для Render (чтобы не выключало)
app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is running!"

def run_flask():
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

# Обработчики команд
@dp.message_handler(commands=['start'])
async def start_handler(message: types.Message):
    await message.answer("Привет! Если вы ищете работу без вложений — напишите «🚀 Хочу попробовать».")

@dp.message_handler(lambda message: message.text == "🚀 Хочу попробовать")
async def description_handler(message: types.Message):
    text = (
        "💼 Описание работы:\n\n"
        "1️⃣ Вы находите заказчика, который нуждается в отзывах.\n"
        "2️⃣ Вы публикуете заказы в нашем канале.\n"
        "3️⃣ Клиенты пишут вам, и вы объясняете им, как правильно написать отзыв.\n"
        "4️⃣ Вы назначаете цену за отзыв.\n\n"
        "💰 Пример:\n"
        "• Заказчик платит 100 ₽, исполнителю — 50 ₽.\n"
        "• Остальное — ваша прибыль.\n"
        "• 15% отдаёте нам как комиссию.\n\n"
        "📌 Можем прислать примеры заказов."
    )
    await message.answer(text)

# Пересылка всех остальных сообщений в группу
@dp.message_handler()
async def forward_to_group(message: types.Message):
    try:
        await bot.send_message(
            GROUP_CHAT_ID,
            f"Новая заявка:\n\nОт @{message.from_user.username or message.from_user.id}:\n{message.text}"
        )
    except Exception as e:
        print(f"Ошибка при пересылке заявки: {e}")

if __name__ == "__main__":
    # Запускаем Flask в отдельном потоке
    threading.Thread(target=run_flask).start()
    # Запускаем бота в режиме polling
    executor.start_polling(dp, skip_updates=True)
