import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Настройки бота
BOT_TOKEN = os.getenv('BOT_TOKEN')
CHANNEL_ID = os.getenv('CHANNEL_ID')

# Если токен не найден в переменных окружения, попробуем прочитать из файла напрямую
if not BOT_TOKEN:
    try:
        with open('.env', 'r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('BOT_TOKEN='):
                    BOT_TOKEN = line.split('=', 1)[1].strip()
                    break
    except FileNotFoundError:
        pass

# Если ID канала не найден, попробуем прочитать из файла
if not CHANNEL_ID:
    try:
        with open('.env', 'r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('CHANNEL_ID='):
                    CHANNEL_ID = line.split('=', 1)[1].strip()
                    break
    except FileNotFoundError:
        pass

# Переводы для разных языков
TRANSLATIONS = {
    'ru': {
        'welcome': 'Добро пожаловать! Выберите язык для работы с ботом:',
        'main_menu': '👋 Добро пожаловать!\nВы обратились в отдел по антикоррупции Агентства по развитию агропромышленности.\n\nВы можете:\n— ✉️ Отправить обращение\n— 📞 Связаться с нами по контактам',
        'menu_send': '✉️ Отправить обращение',
        'menu_contacts': '📞 Контакты',
        'contacts_info': '📞 Телефон доверия: +998 (95) 450-59-50\n📞 Колл-центр: 1342\n🌐 Официальный сайт: agroxizmatlar.uz\n✉️ Электронная почта: garden@agro.uz',
        'contact_request': 'Пожалуйста, поделитесь своим контактом для связи:',
        'contact_button': '📞 Отправить контакт',
        'complaint_request': 'Напишите ваше обращение или жалобу:',
        'submit_button': '📤 Отправить запрос',
        'request_sent': 'Ваше обращение успешно отправлено! Мы рассмотрим его в ближайшее время.',
        'error_contact': 'Пожалуйста, сначала поделитесь своим контактом.',
        'error_language': 'Произошла ошибка. Пожалуйста, выберите язык.',
        'back_button': '⬅️ Главное меню',
        'language_selected': 'Язык выбран: Русский'
    },
    'uz': {
        'welcome': 'Xush kelibsiz! Bot bilan ishlash uchun tilni tanlang:',
        'main_menu': "👋 Xush kelibsiz!\nSiz Agrosanoatni rivojlantirish agentligi korrupsiyaga qarshi bo‘limiga murojaat qildingiz.\n\nSiz quyidagilarni tanlashingiz mumkin:\n— ✉️ Murojaat yuborish\n— 📞 Biz bilan kontaktlar orqali bog‘lanish",
        'menu_send': '✉️ Murojaat yuborish',
        'menu_contacts': '📞 Kontaktlar',
        'contacts_info': '📞 Ishonch telefoni: +998 (95) 450-59-50\n📞 Call-markazi: 1342\n🌐 Rasmiy veb-sayt: agroxizmatlar.uz\n✉️ Elektron pochta manzili: garden@agro.uz',
        'contact_request': 'Iltimos, aloqa uchun kontakt ma\'lumotlaringizni yuboring:',
        'contact_button': '📞 Kontakt yuborish',
        'complaint_request': 'Murojaat yoki shikoyatingizni yozing:',
        'submit_button': '📤 So\'rov yuborish',
        'request_sent': 'Murojaatingiz muvaffaqiyatli yuborildi! Tez orada ko\'rib chiqamiz.',
        'error_contact': 'Iltimos, avval kontakt ma\'lumotlaringizni yuboring.',
        'error_language': 'Xatolik yuz berdi. Iltimos, tilni tanlang.',
        'back_button': '⬅️ Asosiy menyu',
        'language_selected': 'Til tanlandi: O\'zbekcha'
    }
}

# Кнопки для выбора языка
LANGUAGE_BUTTONS = {
    'ru': '🇷🇺 Русский',
    'uz': '🇺🇿 O\'zbekcha'
} 