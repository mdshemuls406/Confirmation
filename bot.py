import os
import sys

# প্রয়োজনীয় লাইব্রেরি অটো ইন্সটল করবে
try:
    import telebot
    import requests
except ImportError:
    print("Installing required packages...")
    os.system(f"{sys.executable} -m pip install pyTelegramBotAPI requests")
    import telebot
    import requests

import time
import threading
import base64
import sqlite3
from telebot import types

# --- কনফিগারেশন ---
BOT_TOKEN = "8563436209:AAHDFAaBExD4zkR7yHHTYdQ2xGKTl2uLHdY"
ADMIN_ID = 6323050876
API_URL = "http://43.173.119.225/api/api/v1/webhook/nRlmI2-8T7x2DAWe1hWxi97qGA1FcCxrNcyCtLTO_Cw/account-push"
COOKIE_DATA = 'fhyfe_14:Shemul16|||csrftoken=e9tl8fe5m4eotreshS1kuCSWByjzNrZE; datr=UFi6R4Datfirr1zr6HRkEL0i; ig_did=8A7AAA7A-32E3-422A-91BA-7511C337F551; wd=360x767; dpr=2; mid=abfWMgABAAECSvO-evKbqLg4cdOu; ds_user_id=43861241378; sessionid=43861241378%3AEviincSZR7vLDj%3A18%3AAYjdNHxh-JEdVM9kZP3txLocWcojVloBDwvCdkodEQ; rur="VLL\\05443861241378\\0541805191672:01fe92390fb1e4e09f8c3d93b00a59ae5371fcc5baada81b6da0e41c6e8ca0138c918e73"||'

bot = telebot.TeleBot(BOT_TOKEN)

# গ্লোবাল ভেরিয়েবল (স্ট্যাটাস চেক করার জন্য)
last_status = None 

# --- ডাটাবেস সেটআপ (ইউজারদের আইডি সেভ রাখার জন্য) ---
def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (chat_id INTEGER PRIMARY KEY)''')
    conn.commit()
    conn.close()

def add_user(chat_id):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO users (chat_id) VALUES (?)', (chat_id,))
    conn.commit()
    conn.close()

def get_all_users():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('SELECT chat_id FROM users')
    users = [row[0] for row in cursor.fetchall()]
    conn.close()
    return users

# --- মেসেজ টেমপ্লেট ও বাটন ---
def get_inline_keyboard():
    markup = types.InlineKeyboardMarkup()
    btn = types.InlineKeyboardButton(text="📥 Download App", url="https://t.me/+KKcsV1MDnQ8zNzJl")
    markup.add(btn)
    return markup

MSG_WORK_ON = """✨✅ INSTAGRAM WORK ON ✅ ✨                ✨✅ INSTAGRAM WORK ON ✅ ✨
━━━━━━━━━━━━━━━━━━━━━
সবাই ফুল স্পিডে কাজ শুরু করুন ⚡

👇 নিচের বাটনের উপর ক্লিক করে অ্যাপটি ডাউনলোড করুন এবং কাজ স্টার্ট করুন ⚡👇

━━━━━━━━━━━━━━━━━━━━━
✨ SHEETSHORT TEAM ✨"""

MSG_WORK_OFF = """✨❌ INSTAGRAM WORK OFF ❌ ✨                    ✨❌ INSTAGRAM WORK OFF ❌ ✨
━━━━━━━━━━━━━━━━━━━━━
সবাই কাজ বন্ধ করুন ❌

👇 নিচের বাটনের উপর ক্লিক করে অ্যাপটি ডাউনলোড করুন এবং কাজ স্টার্ট করুন ⚡👇

━━━━━━━━━━━━━━━━━━━━━
✨ SHEETSHORT TEAM ✨"""

# --- API পুশ এবং চেকার লুপ (প্রতি ১৫ সেকেন্ড পর পর চলবে) ---
def check_api_loop():
    global last_status
    
    encoded_cookie = base64.b64encode(COOKIE_DATA.encode('utf-8')).decode('utf-8')
    payload = f"accounts={encoded_cookie}"
    headers = {
        'Content-Type': 'text/plain',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)' # ব্রাউজারের মত রিকোয়েস্ট করার জন্য
    }

    while True:
        try:
            response = requests.post(API_URL, headers=headers, data=payload, timeout=10)
            current_status = response.status_code
            print(f"[Log] API Checked - Status Code: {current_status}") # টার্মিনালে স্ট্যাটাস দেখাবে
            
            # লজিক: 200 পেলে Work ON, অন্যথায় Work OFF
            if current_status == 200:
                if last_status != 200:
                    send_to_all(MSG_WORK_ON, get_inline_keyboard())
                    last_status = 200
            else:
                if last_status == 200 or last_status is None:
                    send_to_all(MSG_WORK_OFF, get_inline_keyboard())
                    last_status = current_status
                    
        except Exception as e:
            print(f"[Error] API Error: {e}")
            if last_status == 200 or last_status is None:
                send_to_all(MSG_WORK_OFF, get_inline_keyboard())
                last_status = "ERROR"

        time.sleep(15) # ১৫ সেকেন্ড অপেক্ষা

# সব ইউজারকে মেসেজ পাঠানোর ফাংশন
def send_to_all(text, reply_markup=None):
    users = get_all_users()
    for user_id in users:
        try:
            bot.send_message(chat_id=user_id, text=text, reply_markup=reply_markup)
        except Exception:
            pass 

# --- বট কমান্ডস ---

@bot.message_handler(commands=['start'])
def start_command(message):
    add_user(message.chat.id)
    global last_status
    
    bot.reply_to(message, "স্বাগতম! আপনার ডাটা সেভ হয়েছে। বর্তমান স্ট্যাটাস চেক করা হচ্ছে...")
    
    # ইউজার স্টার্ট দেওয়ার সাথে সাথেই তাকে বর্তমান স্ট্যাটাস জানিয়ে দিবে
    if last_status == 200:
        bot.send_message(message.chat.id, MSG_WORK_ON, reply_markup=get_inline_keyboard())
    elif last_status is not None:
        bot.send_message(message.chat.id, MSG_WORK_OFF, reply_markup=get_inline_keyboard())

# ব্রডকাস্ট কমান্ড (শুধুমাত্র অ্যাডমিনের জন্য)
@bot.message_handler(commands=['broadcast'])
def broadcast_command(message):
    if message.chat.id != ADMIN_ID:
        bot.reply_to(message, "❌ আপনার এই কমান্ড ব্যবহার করার অনুমতি নেই।")
        return
    
    msg = bot.reply_to(message, "📝 ব্রডকাস্ট করার জন্য আপনার মেসেজ (টেক্সট, ছবি, ভিডিও, ফাইল বা অডিও) দিন:")
    bot.register_next_step_handler(msg, process_broadcast)

def process_broadcast(message):
    users = get_all_users()
    success = 0
    failed = 0
    
    bot.send_message(ADMIN_ID, "⏳ ব্রডকাস্ট শুরু হয়েছে...")
    
    for user_id in users:
        try:
            bot.copy_message(chat_id=user_id, from_chat_id=message.chat.id, message_id=message.message_id)
            success += 1
        except Exception:
            failed += 1
            
    bot.send_message(ADMIN_ID, f"✅ ব্রডকাস্ট সম্পন্ন হয়েছে!\n\nসফল: {success}\nব্যর্থ: {failed}")

# --- বট স্টার্ট করা ---
if __name__ == '__main__':
    init_db() 
    
    checker_thread = threading.Thread(target=check_api_loop, daemon=True)
    checker_thread.start()
    
    print("Bot is running... Waiting for API response...")
    bot.infinity_polling()
