import os
import logging
from dotenv import load_dotenv
from groq import Groq
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Завантажуємо змінні з .env файлу
load_dotenv()

# --- 1. НАЛАШТУВАННЯ ЛОГУВАННЯ ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- 2. ОТРИМУЄМО ЗМІННІ ---
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# --- 3. НАЛАШТУВАННЯ GROQ (ЗАМІСТЬ GEMINI) ---
groq_client = Groq(api_key=GROQ_API_KEY)

# --- 4. КОМАНДА /start ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "???>? Привіт! Я **Абсурдний Оракулус**!\n\n"
        "Напиши `/ask <будь-яке питання>`, і я дам тобі дивне та смішне передбачення.\n\n"
        "Приклад: `/ask коли прийде весна?`",
        parse_mode="Markdown"
    )

# --- 5. ОСНОВНА ЛОГІКА КОМАНДИ /ask ---
async def ask(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Перевіряємо, чи є текст після команди
    if not context.args:
        await update.message.reply_text(
            "?? Ой, а навіщо ворожити? Напиши щось після `/ask`, наприклад: `/ask чи полетимо ми на Марс?`",
            parse_mode="Markdown"
        )
        return

    user_query = " ".join(context.args)
    logger.info(f"Користувач {update.effective_user.name} запитав: {user_query}")

    # Показуємо індикатор "друкує..."
    await update.message.chat.send_action(action="typing")
    try:
        # Звертаємось до Groq API за абсурдним передбаченням.
        # Використаємо модель llama-3.3-70b-versatile, вона потужна і швидка.
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Ти — Абсурдний Оракулус. Твоя задача — давати короткі, смішні, "
                        "абсурдні та несподівані передбачення на тему, яку задасть користувач. "
                        "Відповідь має бути не довшою за 1-2 речення, доброю та дуже веселою. "
                        "Ніякої логіки, тільки творчість та гумор."
                    ),
                },
                {
                    "role": "user",
                    "content": user_query,
                }
            ],
            model="llama3-70b-8192", # Модель llama3 від Groq
            temperature=1.2, # Робимо відповіді більш креативними
            max_tokens=150,
        )

        # Дістаємо текст передбачення з відповіді Groq
        prediction = chat_completion.choices[0].message.content

        await update.message.reply_text(
            f"?? *Абсурдний Оракулус віщує:* ??\n\n"
            f"«{prediction}»",
            parse_mode="Markdown"
        )

    except Exception as e:
        logger.error(f"Помилка при зверненні до Groq: {e}")
        await update.message.reply_text(
            "????? Сталася якась технічна магія, і Оракул тимчасово онімів. Спробуй ще раз за хвилинку!"
        )

def main():
    if not TELEGRAM_TOKEN or not GROQ_API_KEY:
        logger.error("? Помилка: Не знайдено змінні TELEGRAM_TOKEN або GROQ_API_KEY!")
        logger.error("Переконайся, що вони додані у файл .env або в налаштування середовища на хостингу.")
        return

    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ask", ask))

    logger.info("? Бот успішно запущений і слухає команди!")
    app.run_polling()

if __name__ == "__main__":
    main()