import os
import requests
from datetime import datetime, timedelta, timezone
from jose import jwt
from dotenv import load_dotenv
load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY", "maxfiy_code")
ALGORITM = "HS256"
ACCESS_TOKEN_MINUTES = 30

def create_access_token(data:dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc)+timedelta(minutes=ACCESS_TOKEN_MINUTES)
    to_encode.update({"exp":expire})
    endcode_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITM)
    return endcode_jwt
def get_telegram_link(code:str):
    bot_username = os.getenv("BOT_USERNAME")
    if not bot_username:
        return "Xatolik username topilmadi"
    return f"https://t.me/{bot_username}?start={code}"
def send_telegram_otp(phone:str, code:str):
    token = os.getenv("BOT_TOKEN")
    chat_id = os.getenv("USER_ID")
    if not token or not chat_id:
        print("Xato chat id yoki token yoq")
        return None
    text = f"📞 Telefon {phone}\n Tasdiqlash kodi: {code}"
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    params = {"chat_id": chat_id, "text": text}
    try:
        response = requests.get(url, params=params)
        return response.status_code
    except Exception as e:
        print(f"Qanndaydir xatolik bor {e}")
        return None
    