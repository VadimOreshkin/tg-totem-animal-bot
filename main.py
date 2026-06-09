import json
import requests
from dotenv import load_dotenv
import os
import logging
import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

# ============================================
# LOGGING SETUP / НАСТРОЙКА ЛОГИРОВАНИЯ
# ============================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TOKEN:
    logging.error("Token not found. Check .env file / Токен не найден. Проверьте файл .env")
    exit(1)

# Admin ID for receiving notifications / ID администратора для получения уведомлений
ADMIN_ID = 498240803

# Load quiz questions from JSON file / Загрузка вопросов викторины из JSON файла
with open("questions.json", encoding="utf-8") as f:
    questions = json.load(f)

# In-memory storage for user progress / Хранилище прогресса пользователей в памяти
# Structure: {user_id: {"score": {"animal": points}, "current_questions": index}}
user_data = {}

# Animal to photo path mapping / Соответствие животного и пути к фото
animal_photos = {
    "Африканская Соня": "images/африканская_соня.jpg",
    "Гвинейский Турако": "images/гвинейский_турако.jpg",
    "Дегу": "images/дегу.jpg",
    "Длиннохвостая Неясыть": "images/длиннохвостая_неясыть.jpg",
    "Желтобрюхая Жерлянка": "images/желтобрюхая_жерлянка.jpg",
    "Жирнохвостая Песчанка": "images/жирнохвостая_песчанка.jpg",
    "Змея-Носорог": "images/змея_носорог.jpg",
    "Капибара": "images/капибара.jpg",
    "Капуцин Плакса": "images/капуцин_плакса.jpg"
}


# ============================================
# DATABASE INITIALIZATION / ИНИЦИАЛИЗАЦИЯ БД
# ============================================

def init_db():
    """Create database tables if they don't exist.
    Создаёт таблицы в базе данных, если они не существуют."""
    conn = sqlite3.connect("bot.db")
    cursor = conn.cursor()

    # Table for quiz results / Таблица для результатов викторины
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            result_animal TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Table for user feedback / Таблица для отзывов пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            feedback TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()


init_db()


# ============================================
# TELEGRAM HELPERS / ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ TELEGRAM
# ============================================

async def send_message(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str, photo_path: str = None,
                       keyboard=None):
    """Send a text message, optionally with a photo and inline keyboard.
    Отправляет текстовое сообщение, опционально с фото и инлайн-клавиатурой."""
    if photo_path and os.path.exists(photo_path):
        with open(photo_path, 'rb') as photo:
            if keyboard:
                await update.message.reply_photo(photo=photo, caption=text, reply_markup=keyboard)
            else:
                await update.message.reply_photo(photo=photo, caption=text)
    else:
        if keyboard:
            await update.message.reply_text(text, reply_markup=keyboard)
        else:
            await update.message.reply_text(text)


async def send_result_with_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str, buttons: list,
                                   photo_path: str = None):
    """
    Send a message with an inline keyboard (buttons).
    Отправляет сообщение с встроенной клавиатурой (кнопками).
    """
    keyboard = []
    for row in buttons:
        keyboard_row = []
        for btn in row:
            # Map button text to callback data / Сопоставляем текст кнопки с callback данными
            callback_data = btn.lower().replace(" ", "_").replace("🔄", "").replace("📞", "").replace("📤", "").replace(
                "💬", "")
            if "пройти" in btn:
                callback_data = "restart"
            elif "связаться" in btn:
                callback_data = "contact"
            elif "поделиться" in btn:
                callback_data = "share"
            elif "отзыв" in btn:
                callback_data = "feedback"
            keyboard_row.append(InlineKeyboardButton(btn, callback_data=callback_data))
        keyboard.append(keyboard_row)

    reply_markup = InlineKeyboardMarkup(keyboard)

    if photo_path and os.path.exists(photo_path):
        with open(photo_path, 'rb') as photo:
            await update.message.reply_photo(photo=photo, caption=text, reply_markup=reply_markup)
    else:
        await update.message.reply_text(text, reply_markup=reply_markup)


# ============================================
# QUIZ CORE LOGIC / ОСНОВНАЯ ЛОГИКА ВИКТОРИНЫ
# ============================================

async def start_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start a new quiz for the user.
    Запускает новую викторину для пользователя."""
    user_id = update.effective_user.id
    user_data[user_id] = {"score": {}, "current_questions": 0}
    await send_message(update, context, "🌟 Привет! Добро пожаловать в викторину Твоё Тотемное Я!\n\n"
                                        "📌 Как отвечать: просто отправь цифру (1, 2, 3...), "
                                        "которая стоит рядом с твоим вариантом ответа.\n\n"
                                        "Готов? Поехали! 🚀")
    await ask_question(update, context)
    logging.info(f"User {user_id} started the quiz / Пользователь {user_id} начал викторину")


async def ask_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send the next question to the user.
    Отправляет следующий вопрос пользователю."""
    user_id = update.effective_user.id
    data = user_data.get(user_id)
    if not data:
        return
    q_index = data["current_questions"]

    if q_index < len(questions):
        q = questions[q_index]
        text = q["question"] + "\n"
        for i, ans in enumerate(q["answers"], 1):
            text += f"{i}. {ans['text']}\n"
        await send_message(update, context, text)
    else:
        await show_result(update, context)


async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Process user's answer to a question.
    Обрабатывает ответ пользователя на вопрос."""
    user_id = update.effective_user.id
    text = update.message.text.strip()

    if user_id not in user_data:
        return

    data = user_data[user_id]
    q_index = data["current_questions"]

    if q_index >= len(questions):
        await show_result(update, context)
        return

    # Parse and validate answer / Парсим и проверяем ответ
    try:
        choice = int(text.strip()) - 1
        if choice < 0 or choice >= len(questions[q_index]["answers"]):
            raise ValueError
    except ValueError:
        await send_message(update, context, "❌ Пожалуйста, отправь только цифру (например: 1, 2, 3). Попробуй ещё раз!")
        return

    # Award points to selected animals / Начисляем баллы выбранным животным
    selected_animals = questions[q_index]["answers"][choice]["animals"]
    for animal in selected_animals:
        data["score"][animal] = data["score"].get(animal, 0) + 1

    data["current_questions"] += 1
    logging.info(
        f"User {user_id} answered question {q_index + 1}. Now {data['current_questions']} of {len(questions)}")

    # Move to next question or show result / Переход к следующему вопросу или результату
    if data["current_questions"] == len(questions):
        logging.info("Last question answered, showing result / Последний вопрос, показываю результат")
        await show_result(update, context)
    else:
        await ask_question(update, context)


async def show_result(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Calculate and display the final result with photo and buttons.
    Рассчитывает и показывает финальный результат с фото и кнопками."""
    user_id = update.effective_user.id
    logging.info(f"show_result called for / вызвана для {user_id}")

    if user_id not in user_data:
        await send_message(update, context, "Ошибка. Напишите /start заново.")
        return

    data = user_data[user_id]
    scores = data["score"]

    if not scores:
        await send_message(update, context, "Вы не ответили ни на один вопрос!")
        if user_id in user_data:
            del user_data[user_id]
        return

    # Find animal with maximum score / Находим животное с максимальным счётом
    animal = max(scores, key=scores.get)
    logging.info(f"Result determined / Результат определён: {animal}")

    # Save to database / Сохраняем в базу данных
    try:
        conn = sqlite3.connect("bot.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO quiz_results (user_id, result_animal) VALUES (?, ?)", (user_id, animal))
        conn.commit()
        conn.close()
    except Exception as e:
        logging.error(f"Database error / Ошибка БД: {e}")

    # Get photo path / Получаем путь к фото
    photo_path = animal_photos.get(animal)

    # Notify admin / Уведомляем администратора
    await context.bot.send_message(ADMIN_ID, f"📊 User {user_id} completed quiz\n🐾 Result: {animal}")

    # Result text with guardianship info / Текст результата с информацией об опеке
    result_text = (
        f"✨ Твоё тотемное животное - {animal}! ✨\n\n"
        "🐾 Программа опеки в Московском зоопарке\n\n"
        "Опека — это возможность помочь зоопарку заботиться о животных.\n\n"
        "📌 Что даёт опека?\n"
        "• Именной сертификат опекуна\n"
        "• Бесплатное посещение зоопарка\n"
        "• Фото- и видеоотчёты о питомце\n"
        "• Возможность приезжать к животному\n\n"
        "🌐 Узнать подробности:\n"
        "• Сайт: https://moscowzoo.ru/\n"
        "• Сообщество ВК: https://vk.com/moscowzoo\n"
        "• Программа опеки: https://moscowzoo.ru/about/guardianship/\n\n"
        "👇 Выбери действие:"
    )

    # Action buttons / Кнопки действий
    buttons = [
        ["🔄 Пройти ещё раз"],
        ["📞 Связаться с зоопарком", "📤 Поделиться результатом"],
        ["💬 Оставить отзыв"]
    ]

    # Clean up user data before sending result / Очищаем данные перед отправкой
    if user_id in user_data:
        del user_data[user_id]
        logging.info(f"User {user_id} removed from user_data")

    await send_result_with_buttons(update, context, result_text, buttons, photo_path=photo_path)


async def handle_feedback_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start feedback collection.
    Начинает сбор отзыва."""
    user_id = update.effective_user.id
    if user_id not in user_data:
        user_data[user_id] = {}
    user_data[user_id]["waiting_feedback"] = True
    await send_message(update, context,
                       "💬 Напиши свой отзыв о викторине одним сообщением.\n\nМы будем рады твоему мнению!")


async def handle_feedback_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Save user feedback to database and notify admin.
    Сохраняет отзыв пользователя в базу и уведомляет администратора."""
    user_id = update.effective_user.id
    feedback_text = update.message.text.strip()

    conn = sqlite3.connect("bot.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO feedback (user_id, feedback) VALUES (?, ?)", (user_id, feedback_text))
    conn.commit()
    conn.close()

    await send_message(update, context, "🙏 Спасибо за отзыв! Он поможет нам стать лучше.")
    await context.bot.send_message(ADMIN_ID, f"📝 New feedback from {user_id}:\n{feedback_text}")

    if user_id in user_data:
        del user_data[user_id]


async def handle_share(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle share button.
    Обрабатывает кнопку поделиться результатом."""
    user_id = update.effective_user.id
    conn = sqlite3.connect("bot.db")
    cursor = conn.cursor()
    cursor.execute("SELECT result_animal FROM quiz_results WHERE user_id = ? ORDER BY timestamp DESC LIMIT 1",
                   (user_id,))
    row = cursor.fetchone()
    conn.close()
    last_result = row[0] if row else "неизвестное животное"
    share_text = f"🐾 Моё тотемное животное - {last_result}! ✨\n\nПопробуй и ты: напиши /start боту:"
    await send_message(update, context, f"📤 Поделись результатом с друзьями!\n\n{share_text}")


async def handle_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle contact button.
    Обрабатывает кнопку связаться с зоопарком."""
    await send_message(update, context,
                       "📞 Контакты Московского зоопарка:\n\n• Сайт: https://moscowzoo.ru/\n• Сообщество ВК: https://vk.com/moscowzoo\n• Программа опеки: https://moscowzoo.ru/about/guardianship/")


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle inline button presses.
    Обрабатывает нажатия инлайн-кнопок."""
    query = update.callback_query
    await query.answer()

    data = query.data
    user_id = update.effective_user.id

    if data == "restart":
        await start_quiz(update, context)
    elif data == "contact":
        await handle_contact(update, context)
    elif data == "share":
        await handle_share(update, context)
    elif data == "feedback":
        await handle_feedback_start(update, context)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command.
    Обрабатывает команду /start."""
    await start_quiz(update, context)


# ============================================
# MAIN / ГЛАВНЫЙ
# ============================================

if __name__ == "__main__":
    logging.info("Bot started / Бот запущен...")
    logging.info(f"Admin ID / Администратор: {ADMIN_ID}")

    # Create application / Создаём приложение
    application = Application.builder().token(TOKEN).build()

    # Command handlers / Обработчики команд
    application.add_handler(CommandHandler("start", start_command))

    # Callback handler for inline buttons / Обработчик онлайн-кнопок
    application.add_handler(CallbackQueryHandler(button_callback))

    # Message handlers / Обработчики сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_answer))

    # Feedback handler (separate logic - will be checked in main handler)
    # We'll handle feedback in handle_answer with a flag check

    # Start polling / Запускаем получение обновлений
    application.run_polling(allowed_updates=Update.ALL_TYPES)