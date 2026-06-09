# 🐾 Telegram Quiz Bot — "Your Totem Animal" / «Твоё Тотемное Я»

![Python](https://img.shields.io/badge/Python-3.10+-green.svg)
![Telegram](https://img.shields.io/badge/Telegram-Bot-blue.svg)
![SQLite](https://img.shields.io/badge/SQLite-Database-lightgrey.svg)
![License](https://img.shields.io/badge/License-MIT-blue.svg)

## 📖 About / О проекте

**EN:** Interactive Telegram bot that helps users discover their totem animal through a personality quiz. Users answer questions, receive a result with a photo of their animal, learn about the Moscow Zoo's guardianship program, and can leave feedback.

**RU:** Интерактивный Telegram бот, помогающий пользователям узнать своё тотемное животное через викторину. Пользователи отвечают на вопросы, получают результат с фото животного, узнают о программе опеки Московского зоопарка и могут оставить отзыв.

---

## ✨ Features / Возможности

| Feature | Description |
|---------|-------------|
| Quiz System | 9 questions with multiple choice answers |
| Score Algorithm | Weighted point system to determine the result |
| Photo Sending | Automatic photo delivery in Telegram |
| Inline Keyboard | Interactive buttons for better UX |
| Feedback Collection | Store user feedback in SQLite database |
| Result Sharing | Share results with friends |
| Admin Notifications | Real-time alerts about quiz completions |
| Logging | Comprehensive logging for debugging |

| Возможность | Описание |
|-------------|----------|
| Викторина | 9 вопросов с вариантами ответов |
| Алгоритм подсчёта | Взвешенная система баллов |
| Отправка фото | Автоматическая отправка фото в Telegram |
| Инлайн-клавиатура | Интерактивные кнопки |
| Сбор отзывов | Хранение отзывов в SQLite |
| Шаринг результата | Поделиться результатом с друзьями |
| Уведомления админа | Оповещения о прохождениях |
| Логирование | Подробные логи для отладки |

---

## 🛠 Tech Stack / Технологии

| Technology | Purpose |
|------------|---------|
| Python 3.10+ | Core language |
| python-telegram-bot | Telegram API wrapper |
| SQLite3 | Local database for results & feedback |
| asyncio | Asynchronous event handling |
| logging | Monitoring & debugging |
| python-dotenv | Environment variables management |

---

## 📁 Project Structure / Структура проекта

```
tg_totem_bot/
│
├── main.py                 # Main bot code / Главный код бота
├── questions.json          # Quiz questions / Вопросы викторины
├── .env                    # Environment variables (not in repo)
├── requirements.txt        # Dependencies / Зависимости
├── bot.db                  # SQLite database (auto-created)
├── bot.log                 # Log file (auto-created)
├── .gitignore              # Git ignore rules
│
├── images/                 # Animal photos / Фото животных
│   ├── африканская_соня.jpg
│   ├── гвинейский_турако.jpg
│   ├── дегу.jpg
│   ├── длиннохвостая_неясыть.jpg
│   ├── желтобрюхая_жерлянка.jpg
│   ├── жирнохвостая_песчанка.jpg
│   ├── змея_носорог.jpg
│   ├── капибара.jpg
│   └── капуцин_плакса.jpg
│
└── README.md               # Documentation
```

---

## 🚀 Installation / Установка

### EN:

```bash
# Clone the repository
git clone https://github.com/VadimOreshkin/tg-totem-animal-bot.git
cd tg-totem-animal-bot

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

# Install dependencies
pip install python-telegram-bot python-dotenv
```

### RU:

```bash
# Клонируйте репозиторий
git clone https://github.com/VadimOreshkin/tg-totem-animal-bot.git
cd tg-totem-animal-bot

# Создайте и активируйте виртуальное окружение
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

# Установите зависимости
pip install python-telegram-bot python-dotenv
```

---

## ⚙️ Configuration / Настройка

### EN:

1. **Create a Telegram Bot**
   - Open Telegram and search for `@BotFather`
   - Send `/newbot` and follow instructions
   - Copy the API token

2. **Create `.env` file**
```env
TELEGRAM_TOKEN=your_token_here
```

3. **Set Admin ID in `main.py`**
```python
ADMIN_ID = 123456789  # Your Telegram user ID
```

### RU:

1. **Создайте Telegram бота**
   - Откройте Telegram и найдите `@BotFather`
   - Отправьте `/newbot` и следуйте инструкциям
   - Скопируйте API токен

2. **Создайте файл `.env`**
```env
TELEGRAM_TOKEN=ваш_токен
```

3. **Укажите ID администратора в `main.py`**
```python
ADMIN_ID = 123456789  # Ваш Telegram ID
```

**How to get your Telegram ID:** Message `@userinfobot` on Telegram.

---

## 📝 questions.json Example / Пример

```json
[
  {
    "question": "Где бы вы предпочли жить?",
    "answers": [
      {"text": "В деревьях 🌳", "animals": ["Гвинейский Турако", "Капуцин Плакса"]},
      {"text": "В воде 💧", "animals": ["Капибара"]},
      {"text": "В пустыне 🌵", "animals": ["Жирнохвостая Песчанка"]},
      {"text": "В норе 🕳️", "animals": ["Африканская Соня", "Дегу"]}
    ]
  }
]
```

**Format:** `question` — question text, `answers[].text` — option, `answers[].animals` — animals to award points to.

---

## ▶️ Running the Bot / Запуск бота

```bash
python main.py
```

### Expected output / Ожидаемый вывод:

```
2025-01-15 12:00:00 - INFO - Bot started / Бот запущен...
2025-01-15 12:00:00 - INFO - Admin ID / Администратор: 123456789
```

---

## 🗄️ Database Schema / Схема БД

### Table: `quiz_results` — stores quiz results

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| user_id | INTEGER | Telegram user ID |
| result_animal | TEXT | Totem animal |
| timestamp | DATETIME | Completion time |

### Table: `feedback` — stores user feedback

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| user_id | INTEGER | Telegram user ID |
| feedback | TEXT | Feedback text |
| timestamp | DATETIME | Submission time |

---

## 🤖 Bot Commands / Команды бота

| Command | EN | RU |
|---------|----|----|
| `/start` | Start the quiz | Начать викторину |
| 🔄 Пройти ещё раз | Restart quiz | Перезапустить викторину |
| 📞 Связаться с зоопарком | Get contacts | Получить контакты |
| 📤 Поделиться результатом | Share result | Поделиться результатом |
| 💬 Оставить отзыв | Leave feedback | Оставить отзыв |

---

## 🐾 Animals / Животные

| Animal / Животное |
|-------------------|
| Африканская Соня |
| Гвинейский Турако |
| Дегу |
| Длиннохвостая Неясыть |
| Желтобрюхая Жерлянка |
| Жирнохвостая Песчанка |
| Змея-Носорог |
| Капибара |
| Капуцин Плакса |

---

## 📄 License / Лицензия

MIT License — free for personal and commercial use.

---

## 👨‍💻 Author / Автор

**Vadim Oreshkin**

GitHub: [@VadimOreshkin](https://github.com/VadimOreshkin)

---

⭐ If this project helped you, please give it a star! / Если проект помог, поставьте звезду! ⭐