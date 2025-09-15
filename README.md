# Steam Report Bot by ExcessApache

Telegram бот для отправки жалоб на недобросовестных игроков в Steam.

## ⚠️ ВАЖНОЕ ПРЕДУПРЕЖДЕНИЕ

Этот бот создан для образовательных целей. Использование может нарушать правила Steam. ExcessApache не несет ответственности за возможные блокировки аккаунтов.

## 📦 Установка

1. Клонируйте репозиторий:
git clone https://github.com/ExcessApache/steam-report-bot.git
cd steam-report-bot

2. Установите зависимости:

pip install -r requirements.txt

3. Установите ChromeDriver

4. Настройте config.py:

python
BOT_TOKEN = 'your_bot_token'
STEAM_LOGIN = 'your_steam_login' НЕ ИСПОЛЬЗУЙТЕ ОСНОВНОЙ STEAM АККАУНТ
STEAM_PASSWORD = 'your_steam_password'

🚀 Использование
Запустите бота:

bash
python bot.py
Начните диалог с ботом командой /start

Следуйте инструкциям

📝 Функции
Отправка жалоб на Steam профили

Настраиваемое количество жалоб

Безопасная обработка ошибок

🔧 Технологии
Python 3.8+

Telebot

Selenium WebDriver

Chrome/Chromium

🆘 Поддержка
По вопросам обращайтесь к ExcessApache через Issues.
