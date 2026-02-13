
from telebot import TeleBot, types
import requests
import os
import os
from dotenv import load_dotenv # 1. Buni import qilish
from telebot import TeleBot

load_dotenv() # 2. Buni albatta chaqirish kerak!

bot = TeleBot(os.getenv("BOT_TOKEN"))

@bot.message_handler(commands=["start"])
def start_handler(message):
    # Tugma yaratish
    markup = types.ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)
    button = types.KeyboardButton("Raqamni yuborish", request_contact=True)
    markup.add(button)
    
    bot.send_message(
        message.chat.id, 
        "Xush kelibsiz! Kodni olish uchun pastdagi tugmani bosing:", 
        reply_markup=markup
    )

@bot.message_handler(content_types=["contact"])
def contact_handler(message):
    if message.contact is not None:
        phone = message.contact.phone_number
        if not phone.startswith("+"):
            phone = f"+{phone}"
        
        # Backendga so'rov yuboramiz (Send OTP endpointiga)
        # Port 8000 da ishlayotgan bo'lsa:
        backend_url = f"http://127.0.0.1:8002/send-otp?phone={phone}"
        
        try:
            response = requests.post(backend_url)
            if response.status_code == 200:
                data = response.json()
                # Backenddan kelgan kodni bot orqali ko'rsatamiz
                # Eslatma: Aslida kodni botda ko'rsatish xavfsiz emas, 
                # lekin siz o'rganish uchun shunday qilsangiz bo'ladi.
                bot.send_message(message.chat.id, f"Sizning tasdiqlash kodingiz: {data.get('otp')}")
            else:
                bot.send_message(message.chat.id, "Xatolik yuz berdi. Backendni tekshiring.")
        except Exception as e:
            bot.send_message(message.chat.id, f"Backendga ulanib bo'lmadi: {e}")

print("ishlamoqda...")
bot.infinity_polling()