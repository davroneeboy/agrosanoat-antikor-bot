import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from telegram.constants import ParseMode

from config import BOT_TOKEN, CHANNEL_ID, TRANSLATIONS, LANGUAGE_BUTTONS
from database import Database

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Инициализация базы данных
db = Database()

class UserState:
    """Состояния пользователя в боте"""
    CHOOSING_LANGUAGE = "choosing_language"
    MAIN_MENU = "main_menu"
    WAITING_CONTACT = "waiting_contact"
    WAITING_COMPLAINT = "waiting_complaint"

# Словарь для хранения состояний пользователей
user_states = {}

def get_text(user_id: int, key: str) -> str:
    """Получает текст на языке пользователя"""
    language = db.get_user_language(user_id) or 'ru'
    return TRANSLATIONS[language].get(key, TRANSLATIONS['ru'].get(key, key))

async def send_complaint_to_channel(complaint_data: dict, context: ContextTypes.DEFAULT_TYPE):
    """Отправляет обращение в телеграм канал"""
    if not CHANNEL_ID:
        logger.warning("CHANNEL_ID не настроен, обращение не будет отправлено в канал")
        return False
    
    try:
        contact = complaint_data.get('contact', {})
        language = complaint_data.get('language', 'ru')
        
        # Формируем сообщение для канала
        if language == 'ru':
            message_text = f"""🚨 **НОВОЕ ОБРАЩЕНИЕ ПО КОРРУПЦИИ**

📋 **ID обращения:** #{complaint_data['id']}
📅 **Дата:** {complaint_data['created_at'][:19].replace('T', ' ')}
🌐 **Язык:** Русский

👤 **Контактная информация:**
• Имя: {contact.get('first_name', 'Не указано')}
• Фамилия: {contact.get('last_name', 'Не указано')}
• Телефон: {contact.get('phone_number', 'Не указан')}
• Telegram ID: {contact.get('user_id', 'Не указан')}

📝 **Текст обращения:**
{complaint_data['text']}

---
Статус: 🆕 Новое"""
        else:
            message_text = f"""🚨 **KORRUPSIYA BO'YICHA YANGI MUROJAAT**

📋 **Murojaat ID:** #{complaint_data['id']}
📅 **Sana:** {complaint_data['created_at'][:19].replace('T', ' ')}
🌐 **Til:** O'zbekcha

👤 **Kontakt ma'lumotlari:**
• Ism: {contact.get('first_name', 'Ko\'rsatilmagan')}
• Familiya: {contact.get('last_name', 'Ko\'rsatilmagan')}
• Telefon: {contact.get('phone_number', 'Ko\'rsatilmagan')}
• Telegram ID: {contact.get('user_id', 'Ko\'rsatilmagan')}

📝 **Murojaat matni:**
{complaint_data['text']}

---
Holat: 🆕 Yangi"""
        
        # Отправляем в канал
        await context.bot.send_message(
            chat_id=CHANNEL_ID,
            text=message_text,
            parse_mode=ParseMode.MARKDOWN
        )
        
        logger.info(f"Обращение #{complaint_data['id']} отправлено в канал {CHANNEL_ID}")
        return True
        
    except Exception as e:
        logger.error(f"Ошибка при отправке в канал: {e}")
        return False

def get_user_id(update):
    if hasattr(update, 'effective_user') and update.effective_user:
        return update.effective_user.id
    elif hasattr(update, 'from_user') and update.from_user:
        return update.from_user.id
    elif hasattr(update, 'message') and update.message and hasattr(update.message, 'from_user'):
        return update.message.from_user.id
    return None

def main_menu_keyboard(user_id):
    return ReplyKeyboardMarkup([
        [get_text(user_id, 'menu_send')],
        [get_text(user_id, 'menu_contacts')]
    ], resize_keyboard=True)

async def show_main_menu(update, context):
    user_id = get_user_id(update)
    if user_id is None:
        return
    user_states[user_id] = UserState.MAIN_MENU
    # Если это сообщение (Message)
    if hasattr(update, 'message') and update.message:
        await update.message.reply_text(
            get_text(user_id, 'main_menu'),
            reply_markup=main_menu_keyboard(user_id)
        )
    # Если это CallbackQuery
    elif hasattr(update, 'edit_message_text'):
        # Сначала убираем inline-клавиатуру
        await update.edit_message_text(get_text(user_id, 'main_menu'))
        # Затем отправляем главное меню с кнопками
        await context.bot.send_message(
            chat_id=user_id,
            text=get_text(user_id, 'main_menu'),
            reply_markup=main_menu_keyboard(user_id)
        )

async def main_menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = get_user_id(update)
    if user_id is None:
        return
    text = update.message.text
    lang = db.get_user_language(user_id) or 'ru'
    if text == get_text(user_id, 'menu_send'):
        # Запрос контакта
        user_states[user_id] = UserState.WAITING_CONTACT
        keyboard = [[KeyboardButton(get_text(user_id, 'contact_button'), request_contact=True)]]
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
        await update.message.reply_text(get_text(user_id, 'contact_request'), reply_markup=reply_markup)
    elif text == get_text(user_id, 'menu_contacts'):
        await update.message.reply_text(get_text(user_id, 'contacts_info'))
        await show_main_menu(update, context)
    else:
        await show_main_menu(update, context)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user_id = get_user_id(update)
    if user_id is None:
        return
    
    # Создаем кнопки для выбора языка
    keyboard = [
        [InlineKeyboardButton(LANGUAGE_BUTTONS['ru'], callback_data='lang_ru')],
        [InlineKeyboardButton(LANGUAGE_BUTTONS['uz'], callback_data='lang_uz')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "Добро пожаловать! Выберите язык для работы с ботом:\n\n"
        "Xush kelibsiz! Bot bilan ishlash uchun tilni tanlang:",
        reply_markup=reply_markup
    )
    user_states[user_id] = UserState.CHOOSING_LANGUAGE

async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора языка"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    language = query.data.split('_')[1]  # lang_ru -> ru
    
    # Сохраняем выбранный язык
    db.set_user_language(user_id, language)
    await query.edit_message_text(get_text(user_id, 'language_selected'))
    await show_main_menu(query, context)

async def contact_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик получения контакта"""
    user_id = get_user_id(update)
    if user_id is None:
        return
    
    if user_id not in user_states or user_states[user_id] != UserState.WAITING_CONTACT:
        return
    
    if update.message.text == get_text(user_id, 'back_button'):
        await show_main_menu(update, context)
        return

    contact = update.message.contact
    if contact:
        # Сохраняем контакт
        contact_data = {
            'phone_number': contact.phone_number,
            'first_name': contact.first_name,
            'last_name': contact.last_name,
            'user_id': contact.user_id
        }
        db.set_user_contact(user_id, contact_data)
        
        # Переходим к вводу обращения
        user_states[user_id] = UserState.WAITING_COMPLAINT
        
        # Убираем клавиатуру и запрашиваем обращение
        await update.message.reply_text(
            get_text(user_id, 'complaint_request'),
            reply_markup=ReplyKeyboardMarkup(
                [[get_text(user_id, 'back_button')]], resize_keyboard=True
            )
        )

async def complaint_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик получения обращения"""
    user_id = get_user_id(update)
    if user_id is None:
        return
    
    if user_id not in user_states or user_states[user_id] != UserState.WAITING_COMPLAINT:
        return
    
    if update.message.text == get_text(user_id, 'back_button'):
        await show_main_menu(update, context)
        return

    # Проверяем, есть ли контакт
    if not db.get_user_contact(user_id):
        await update.message.reply_text(get_text(user_id, 'error_contact'))
        return
    
    complaint_text = update.message.text
    language = db.get_user_language(user_id) or 'ru'
    
    # Сохраняем обращение
    complaint_id = db.add_complaint(user_id, complaint_text, language)
    
    # Создаем кнопку для отправки
    keyboard = [[InlineKeyboardButton(get_text(user_id, 'submit_button'), callback_data=f'submit_{complaint_id}')]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"📝 Ваше обращение:\n\n{complaint_text}\n\n"
        f"Нажмите кнопку ниже для отправки:",
        reply_markup=reply_markup
    )

async def submit_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик отправки обращения"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    complaint_id = int(query.data.split('_')[1])
    
    # Получаем данные обращения
    complaints = db.get_all_complaints()
    complaint = next((c for c in complaints if c["id"] == complaint_id), None)
    
    if complaint:
        # Отправляем в канал
        success = await send_complaint_to_channel(complaint, context)
        
        if success:
            await query.edit_message_text(get_text(user_id, 'request_sent'))
        else:
            await query.edit_message_text(
                get_text(user_id, 'request_sent') + "\n\n⚠️ Внимание: Обращение сохранено, но не отправлено в канал (проверьте настройки CHANNEL_ID)"
            )
    else:
        await query.edit_message_text("❌ Ошибка: обращение не найдено")
    
    # Возврат в главное меню
    await context.bot.send_message(
        chat_id=user_id,
        text=get_text(user_id, 'main_menu'),
        reply_markup=main_menu_keyboard(user_id)
    )
    user_states[user_id] = UserState.MAIN_MENU

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    user_id = get_user_id(update)
    if user_id is None:
        return
    language = db.get_user_language(user_id) or 'ru'
    
    if language == 'ru':
        help_text = """
🤖 Бот для приема обращений по коррупции

📋 Как использовать:
1. Выберите язык (русский или узбекский)
2. Поделитесь своим контактом
3. Напишите ваше обращение или жалобу
4. Нажмите кнопку "Отправить запрос"

📞 Ваше обращение будет рассмотрено в ближайшее время.

Команды:
/start - Начать работу с ботом
/help - Показать эту справку
        """
    else:
        help_text = """
🤖 Korrupsiya bo'yicha murojaatlarni qabul qilish boti

📋 Qanday ishlatish:
1. Tilni tanlang (rus yoki o'zbek)
2. Kontakt ma'lumotlaringizni yuboring
3. Murojaat yoki shikoyatingizni yozing
4. "So'rov yuborish" tugmasini bosing

📞 Murojaatingiz tez orada ko'rib chiqiladi.

Buyruqlar:
/start - Bot bilan ishlashni boshlash
/help - Ushbu yordamni ko'rsatish
        """
    
    await update.message.reply_text(help_text)

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ошибок"""
    logger.error(f"Exception while handling an update: {context.error}")

def main():
    """Основная функция запуска бота"""
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN не найден в переменных окружения!")
        return
    
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Добавляем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(language_callback, pattern='^lang_'))
    application.add_handler(CallbackQueryHandler(submit_callback, pattern='^submit_'))
    application.add_handler(MessageHandler(filters.CONTACT, contact_handler))
    
    menu_send_ru = TRANSLATIONS['ru']['menu_send']
    menu_send_uz = TRANSLATIONS['uz']['menu_send']
    menu_contacts_ru = TRANSLATIONS['ru']['menu_contacts']
    menu_contacts_uz = TRANSLATIONS['uz']['menu_contacts']
    pattern = f'^({menu_send_ru}|{menu_send_uz}|{menu_contacts_ru}|{menu_contacts_uz})$'
    application.add_handler(MessageHandler(filters.Regex(pattern), main_menu_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, complaint_handler))
    
    # Обработчик ошибок
    application.add_error_handler(error_handler)
    
    # Запускаем бота
    logger.info("Бот запущен...")
    if CHANNEL_ID:
        logger.info(f"Обращения будут отправляться в канал: {CHANNEL_ID}")
    else:
        logger.warning("CHANNEL_ID не настроен! Обращения не будут отправляться в канал")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main() 