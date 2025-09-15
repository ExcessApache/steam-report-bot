# Steam Report Bot by ExcessApache
Telegram бот для отправки жалоб на недобросовестных игроков в Steam.

⚠️ ВАЖНОЕ ПРЕДУПРЕЖДЕНИЕ
Использование этого бота может нарушать правила Steam. ExcessApache не несет ответственности за возможные блокировки аккаунтов. Используйте только для образовательных целей и реальных нарушений.

📦 Установка
Клонируйте репозиторий:

bash
git clone https://github.com/ExcessApache/steam-report-bot.git
cd steam-report-bot
Установите зависимости:

bash
pip install -r requirements.txt
Установите ChromeDriver:

Скачайте с официального сайта

Или установите через пакетный менеджер:

bash
# Для Ubuntu/Debian
sudo apt-get install chromium-chromedriver

# Для Windows (через Chocolatey)
choco install chromedriver
⚙️ Настройка
Создайте бота через @BotFather в Telegram

Получите API токен

Отредактируйте файл config.py:

python
BOT_TOKEN = 'your_bot_token_here'  # Токен от @BotFather
STEAM_LOGIN = 'your_steam_login'  # Логин Steam аккаунта НЕ ИСПОЛЬЗУЙТЕ ОСНОВНОЙ STEAM АККАУНТ
STEAM_PASSWORD = 'your_steam_password'  # Пароль Steam аккаунта
MAX_REPORTS = 3  # Максимальное количество жалоб за раз
DELAY_BETWEEN_REPORTS = 10  # Задержка между жалобами в секундах
🚀 Запуск
bash
python bot.py
📝 Использование
Начните общение с ботом командой /start

Отправьте ссылку на Steam профиль нарушителя

Укажите количество жалоб (рекомендуется не более 3)

Укажите причину жалобы

Подтвердите отправку

⚠️ Ограничения
Желательно 3 жалобы за раз

Обязательная задержка между запросами

Требуется ручное подтверждение каждой жалобы

Создано ExcessApache для борьбы с нечестными игроками 🎯
