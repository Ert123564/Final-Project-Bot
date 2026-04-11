import sqlite3
import telebot
from telebot import util
import time
from config import token
from telebot import types
import random
bot = telebot.TeleBot(token)

motivations = [
    "🌟 Успех — это сумма небольших усилий, повторяющихся изо дня в день.",
    "🚀 Твои возможности ограничены только твоим воображением.",
    "💡 Ошибки — это доказательство того, что ты пытаешься.",
    "🔥 Не останавливайся, пока не будешь гордиться собой!",
    "📈 Маленький шаг вперед — это уже прогресс.",
    "🎯 Твоя единственная преграда — это ты сам. Разрушь её!",
    "🤖 Даже самый сложный код начинается с первой строки. Пиши дальше!",
    "🏆 Побеждает не тот, кто не падал, а тот, кто встал на один раз больше."
]

def init_db():
    conn = sqlite3.connect('database_db.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, 
            username TEXT,
            first_name TEXT,
            Lesson_M TEXT,
            Lesson_T TEXT,
            Lesson_W TEXT,
            Lesson_Th TEXT,
            Lesson_F TEXT,
            Lesson_St TEXT,
            Lesson_Su TEXT
                   
        )
    ''')
    conn.commit()
    conn.close()
    conn = sqlite3.connect('database_db.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS SLessosns (
            id INTEGER PRIMARY KEY,
            Time_h INTEGER,
            Time_m INTEGER, 
            Lesson_M TEXT,
            Lesson_T TEXT,
            Lesson_W TEXT,
            Lesson_Th TEXT,
            Lesson_F TEXT,
            Lesson_St TEXT,
            Lesson_Su TEXT
                   
        )
    ''')
    conn.commit()
    conn.close()


@bot.message_handler(commands=['start'])
def save_user(message):
    uid = message.from_user.id
    uname = message.from_user.username
    fname = message.from_user.first_name

    conn = sqlite3.connect('database_db.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO users (id, username, first_name) VALUES (?, ?, ?)",
        (uid, uname, fname)
    )
    conn.commit()
    conn.close()
    bot.reply_to(message, "Привет! Я Бот расписание. Напиши /help, чтобы начать.")

@bot.message_handler(commands=['help'])
def send_help(message):
    bot.reply_to(message, "/my_les - твое расписание, /school - распиание всех уроков школы")
    
@bot.message_handler(commands=['my_les'])
def show_schedule(message):
    uid = message.from_user.id
    conn = sqlite3.connect('database_db.db')
    cursor = conn.cursor()
    

    cursor.execute("""
        SELECT Lesson_M, Lesson_T, Lesson_W, Lesson_Th, Lesson_F, Lesson_St, Lesson_Su 
        FROM users WHERE id = ?
    """, (uid,))
    
    row = cursor.fetchone()
    conn.close()

    if row:

        days = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]
        response = "📅 **Ваше расписание:**\n\n"
        
        for day_name, lesson in zip(days, row):
            lesson_text = lesson if lesson else "Выходной/Не указано"
            response += f"🔹 **{day_name}**: {lesson_text}\n"
        
        bot.send_message(message.chat.id, response, parse_mode="Markdown")
    else:
        bot.reply_to(message, "Вас нет в базе данных. Нажмите /start")

@bot.message_handler(commands=['school'])
def school_menu(message):

    markup = types.InlineKeyboardMarkup(row_width=2)
    

    btn_m = types.InlineKeyboardButton("Понедельник", callback_data="day_Lesson_M")
    btn_t = types.InlineKeyboardButton("Вторник", callback_data="day_Lesson_T")
    btn_w = types.InlineKeyboardButton("Среда", callback_data="day_Lesson_W")
    btn_th = types.InlineKeyboardButton("Четверг", callback_data="day_Lesson_Th")
    btn_f = types.InlineKeyboardButton("Пятница", callback_data="day_Lesson_F")
    btn_st = types.InlineKeyboardButton("Суббота", callback_data="day_Lesson_St")
    
    markup.add(btn_m, btn_t, btn_w, btn_th, btn_f, btn_st)
    
    bot.send_message(message.chat.id, "Выбери день недели, чтобы увидеть расписание:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('day_'))
def show_day_schedule(call):

    column_name = call.data.replace("day_", "") 
    
    conn = sqlite3.connect('database_db.db')
    cursor = conn.cursor()
    query = f"SELECT Time_h, Time_m, {column_name} FROM SLessosns ORDER BY Time_h, Time_m"
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()

    day_titles = {
        "Lesson_M": "Понедельник", "Lesson_T": "Вторник", "Lesson_W": "Среда",
        "Lesson_Th": "Четверг", "Lesson_F": "Пятница", "Lesson_St": "Суббота"
    }

    if rows:
        response = f"📅 **Расписание на {day_titles[column_name]}:**\n\n"
        for h, m, lesson in rows:
            if lesson:
                time_str = f"{h:02}:{m:02}"
                response += f"⏰ {time_str} — {lesson}\n"
        
        bot.edit_message_text(chat_id=call.message.chat.id, 
                              message_id=call.message.message_id, 
                              text=response, 
                              parse_mode="Markdown")
    else:
        bot.answer_callback_query(call.id, "Расписание пока не заполнено!")
    
@bot.message_handler(commands=['motivation'])
def send_motivation(message):
    random_quote = random.choice(motivations)
    bot.reply_to(message, random_quote)

@bot.message_handler(commands=['stop'])
def send_help(message):
    bot.reply_to(message, "бб")
    bot.stop_polling()

if __name__ == "__main__":
    init_db()
    print("запущен")
    bot.polling()
    print("x")
