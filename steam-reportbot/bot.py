import telebot
from telebot import types
import time
import threading
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import config

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('SteamReporter')

# Создаем экземпляр бота
bot = telebot.TeleBot(config.BOT_TOKEN)

user_data = {}

class SteamReporter:
    def __init__(self):
        self.driver = None
        self.setup_driver()
    
    def setup_driver(self):
        try:
            options = webdriver.ChromeOptions()
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            
            if config.HEADLESS_MODE:
                options.add_argument('--headless')
            
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            options.add_argument(f'--user-agent={config.USER_AGENT}')
            
            self.driver = webdriver.Chrome(options=options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            logger.info("ChromeDriver успешно запущен")
            
        except Exception as e:
            logger.error(f"Ошибка при запуске ChromeDriver: {e}")
            raise
    
    def login_to_steam(self):
        try:
            logger.info("Выполняю вход в Steam...")
            self.driver.get("https://store.steampowered.com/login/")
            
            # Ввод логина
            username_field = WebDriverWait(self.driver, config.REQUEST_TIMEOUT).until(
                EC.presence_of_element_located((By.ID, "input_username"))
            )
            username_field.send_keys(config.STEAM_LOGIN)
            
            # Ввод пароля
            password_field = self.driver.find_element(By.ID, "input_password")
            password_field.send_keys(config.STEAM_PASSWORD)
            password_field.send_keys(Keys.RETURN)
            
            # Ожидание входа
            WebDriverWait(self.driver, config.REQUEST_TIMEOUT).until(
                EC.presence_of_element_located((By.ID, "account_pulldown"))
            )
            
            logger.info("Успешный вход в Steam аккаунт")
            return True
            
        except TimeoutException:
            logger.error("Таймаут при входе в Steam")
            return False
        except Exception as e:
            logger.error(f"Ошибка входа в Steam: {e}")
            return False
    
    def send_report(self, profile_url, reason):
        """Отправка жалобы на профиль"""
        try:
            logger.info(f"Отправляю жалобу на профиль: {profile_url}")
            
            # Переход на профиль
            self.driver.get(profile_url)
            
            # Ожидание загрузки профиля
            WebDriverWait(self.driver, config.REQUEST_TIMEOUT).until(
                EC.presence_of_element_located((By.CLASS_NAME, "profile_header"))
            )
            
            # Поиск и нажатие кнопки меню
            menu_button = WebDriverWait(self.driver, config.REQUEST_TIMEOUT).until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(@class, 'btn_profile_action') and contains(text(), 'Ещё')]"))
            )
            menu_button.click()
            
            # Выбор пункта "Пожаловаться"
            report_option = WebDriverWait(self.driver, config.REQUEST_TIMEOUT).until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Пожаловаться')]"))
            )
            report_option.click()
            
            # Выбор причины
            time.sleep(2)
            reason_dropdown = WebDriverWait(self.driver, config.REQUEST_TIMEOUT).until(
                EC.element_to_be_clickable((By.ID, "category_select"))
            )
            reason_dropdown.click()
            
            # Выбор конкретной причины
            if "чит" in reason.lower() or "читер" in reason.lower():
                reason_xpath = "//option[contains(text(), 'Читер')]"
            elif "мошенник" in reason.lower() or "scam" in reason.lower():
                reason_xpath = "//option[contains(text(), 'Мошенничество')]"
            else:
                reason_xpath = "//option[contains(text(), 'Другое')]"
            
            specific_reason = WebDriverWait(self.driver, config.REQUEST_TIMEOUT).until(
                EC.element_to_be_clickable((By.XPATH, reason_xpath))
            )
            specific_reason.click()
            
            # Ввод описания
            description = WebDriverWait(self.driver, config.REQUEST_TIMEOUT).until(
                EC.presence_of_element_located((By.ID, "description"))
            )
            description.send_keys(f"{reason} | Reported by Bot")
            
            # Отправка жалобы
            submit_button = self.driver.find_element(By.ID, "submit_btn")
            submit_button.click()
            
            # Ожидание подтверждения
            time.sleep(3)
            
            logger.info("Жалоба успешно отправлена")
            return True
            
        except TimeoutException:
            logger.error("Таймаут при отправке жалобы")
            return False
        except NoSuchElementException:
            logger.error("Элемент не найден на странице")
            return False
        except Exception as e:
            logger.error(f"Ошибка при отправке жалобы: {e}")
            return False
    
    def close(self):
        """Закрытие драйвера"""
        if self.driver:
            self.driver.quit()
            logger.info("ChromeDriver закрыт")

# Команда старт
@bot.message_handler(commands=['start'])
def send_welcome(message):
    markup = types.ReplyKeyboardRemove(selective=False)
    
    welcome_text = """
🎮 *Steam Report Bot by ExcessApache* 🎮

Привет! Я помогу тебе бороться с недобросовестными игроками в Steam.

*Как использовать:*
1. Отправь мне ссылку на Steam профиль нарушителя
2. Укажи количество жалоб (рекомендуется 1-3)
3. Опиши причину жалобы

⚠️ *Внимание:* Используй бота responsibly! Массовые жалобы могут привести к блокировке аккаунта.

Для начала отправь ссылку на профиль Steam.
    """
    
    bot.send_message(message.chat.id, welcome_text, parse_mode='Markdown', reply_markup=markup)
    logger.info(f"Пользователь {message.chat.id} запустил бота")

# Обработчик текстовых сообщений
@bot.message_handler(content_types=['text'])
def handle_text(message):
    chat_id = message.chat.id
    text = message.text.strip()
    
    if 'steamcommunity.com' in text:
        user_data[chat_id] = {'profile_url': text}
        msg = bot.send_message(chat_id, "✅ Ссылка принята! Теперь укажи количество жалоб (1-3):")
        bot.register_next_step_handler(msg, process_count_step)
        logger.info(f"Пользователь {chat_id} отправил ссылку: {text}")
    
    elif chat_id in user_data:
        if 'profile_url' in user_data[chat_id] and 'count' not in user_data[chat_id]:
            process_count_step(message)
        elif 'count' in user_data[chat_id] and 'reason' not in user_data[chat_id]:
            process_reason_step(message)
    else:
        bot.send_message(chat_id, "Для начала отправь ссылку на Steam профиль.")

def process_count_step(message):
    chat_id = message.chat.id
    try:
        count = int(message.text)
        if count <= 0:
            bot.send_message(chat_id, "❌ Число должно быть положительным. Попробуй снова.")
            return
        if count > config.MAX_REPORTS:
            bot.send_message(chat_id, f"❌ Слишком много! Максимум {config.MAX_REPORTS}. Попробуй снова.")
            return
            
        user_data[chat_id]['count'] = count
        msg = bot.send_message(chat_id, "📝 Теперь опиши причину жалобы:")
        bot.register_next_step_handler(msg, process_reason_step)
        logger.info(f"Пользователь {chat_id} указал количество жалоб: {count}")
    except ValueError:
        bot.send_message(chat_id, "❌ Пожалуйста, введи число. Попробуй снова.")

def process_reason_step(message):
    chat_id = message.chat.id
    reason = message.text
    user_data[chat_id]['reason'] = reason
    
    markup = types.ReplyKeyboardMarkup(row_width=2)
    itembtn1 = types.KeyboardButton('✅ Да')
    itembtn2 = types.KeyboardButton('❌ Нет')
    markup.add(itembtn1, itembtn2)
    
    confirm_text = f"""
📋 *Подтверждение жалобы:*

*Профиль:* {user_data[chat_id]['profile_url']}
*Количество жалоб:* {user_data[chat_id]['count']}
*Причина:* {reason}

Нажми '✅ Да' для подтверждения отправки.
    """
    
    bot.send_message(chat_id, confirm_text, parse_mode='Markdown', reply_markup=markup)
    bot.register_next_step_handler(message, process_confirmation)
    logger.info(f"Пользователь {chat_id} указал причину: {reason}")

def process_confirmation(message):
    chat_id = message.chat.id
    if message.text == '✅ Да':
        bot.send_message(chat_id, "⚡ Начинаю отправку жалоб... Это займет несколько минут.", 
                        reply_markup=types.ReplyKeyboardRemove())
        
        thread = threading.Thread(target=send_reports_thread, args=(chat_id,))
        thread.start()
        logger.info(f"Пользователь {chat_id} подтвердил отправку жалоб")
    else:
        bot.send_message(chat_id, "❌ Отменено. Для нового запроса отправь ссылку на профиль.", 
                        reply_markup=types.ReplyKeyboardRemove())
        if chat_id in user_data:
            del user_data[chat_id]
        logger.info(f"Пользователь {chat_id} отменил отправку")

def send_reports_thread(chat_id):
    """Поток для отправки жалоб"""
    try:
        profile_url = user_data[chat_id]['profile_url']
        count = user_data[chat_id]['count']
        reason = user_data[chat_id]['reason']
        
        reporter = SteamReporter()
        success_count = 0
        
        if reporter.login_to_steam():
            for i in range(count):
                bot.send_message(chat_id, f"📤 Отправляю жалобу {i+1} из {count}...")
                
                if reporter.send_report(profile_url, reason):
                    success_count += 1
                
                if i < count - 1:
                    time.sleep(config.DELAY_BETWEEN_REPORTS)
            
            reporter.close()
            
            result_text = f"""
✅ *Готово!* Отправлено {success_count} из {count} жалоб.

*Профиль:* {profile_url}
*Причина:* {reason}

Спасибо за использование бота ExcessApache! 🎯
            """
            
            bot.send_message(chat_id, result_text, parse_mode='Markdown')
            logger.info(f"Успешно отправлено {success_count}/{count} жалоб для пользователя {chat_id}")
        
        else:
            bot.send_message(chat_id, "❌ Ошибка входа в Steam. Проверь логин и пароль в config.py")
            logger.error(f"Ошибка входа в Steam для пользователя {chat_id}")
            
    except Exception as e:
        error_msg = f"❌ Критическая ошибка: {str(e)}"
        bot.send_message(chat_id, error_msg)
        logger.error(f"Ошибка в потоке отправки для пользователя {chat_id}: {e}")
    
    finally:
        if chat_id in user_data:
            del user_data[chat_id]

# Обработчик ошибок
@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    bot.send_message(message.chat.id, "❌ Неизвестная команда. Используй /start для начала.")

# Запуск бота
if __name__ == '__main__':
    logger.info("🚀 Запуск Steam Report Bot by ExcessApache...")
    print("Бот запущен! Нажми Ctrl+C для остановки.")
    
    try:
        bot.infinity_polling(timeout=60, long_polling_timeout=60)
    except Exception as e:
        logger.error(f"Ошибка при запуске бота: {e}")
    finally:
        logger.info("Бот остановлен")