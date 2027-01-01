import json
from questions import QUESTIONS_REAL as QUESTIONS
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask
import threading, random, os
from PIL import Image, ImageDraw

TOKEN = os.environ.get("TOKEN")
bot = telebot.TeleBot(TOKEN)

GRADES = {
    "1st": {"name": "الأول متوسط", "subjects": {
        "math": {"name": "الرياضيات", "chapters": 10},
        "arabic": {"name": "العربية", "chapters": 10},
        "english": {"name": "الانكليزية", "chapters": 8},
        "islamic": {"name": "الاسلامية", "chapters": 5},
        "chem": {"name": "الكيمياء", "chapters": 7},
        "phys": {"name": "الفيزياء", "chapters": 8},
        "bio": {"name": "الاحياء", "chapters": 6},
        "social": {"name": "الاجتماعيات", "chapters": 5},
        "computer": {"name": "الحاسوب", "chapters": 4},
        "ethics": {"name": "الاخلاقية", "chapters": 5},
    }},
    "2nd": {"name": "الثاني متوسط", "subjects": {
        "math": {"name": "الرياضيات", "chapters": 10},
        "arabic": {"name": "العربية", "chapters": 10},
        "english": {"name": "الانكليزية", "chapters": 8},
        "islamic": {"name": "الاسلامية", "chapters": 5},
        "chem": {"name": "الكيمياء", "chapters": 7},
        "phys": {"name": "الفيزياء", "chapters": 8},
        "bio": {"name": "الاحياء", "chapters": 6},
        "social": {"name": "الاجتماعيات", "chapters": 5},
        "computer": {"name": "الحاسوب", "chapters": 4},
        "ethics": {"name": "الاخلاقية", "chapters": 5},
    }},
    "3rd": {"name": "الثالث متوسط", "subjects": {
        "math": {"name": "الرياضيات", "chapters": 10},
        "arabic": {"name": "العربية", "chapters": 10},
        "english": {"name": "الانكليزية", "chapters": 8},
        "islamic": {"name": "الاسلامية", "chapters": 5},
        "chem": {"name": "الكيمياء", "chapters": 7},
        "phys": {"name": "الفيزياء", "chapters": 8},
        "bio": {"name": "الاحياء", "chapters": 6},
        "social": {"name": "الاجتماعيات", "chapters": 6},
    }},
    "4th": {"name": " الرابع علمي", "subjects": {
        "math": {"name": "الرياضيات", "chapters": 6},
        "arabic": {"name": "العربية", "chapters": 10},
        "english": {"name": "الانكليزية", "chapters": 7},
        "islamic": {"name": "الاسلامية", "chapters": 5},
        "chem": {"name": "الكيمياء", "chapters": 7},
        "phys": {"name": "الفيزياء", "chapters": 8},
        "bio": {"name": "الاحياء", "chapters": 6},
        "computer": {"name": "الحاسوب", "chapters": 4},
        "baath": {"name": "جرائم حزب البعث البائد", "chapters": 5},
    }},
    "5th": {"name": "الخامس علمي", "subjects": {
        "math": {"name": "الرياضيات", "chapters": 6},
        "arabic": {"name": "العربي", "chapters": 10},
        "english": {"name": "الانكليزي", "chapters": 8},
        "chem": {"name": "الكيمياء", "chapters": 7},
        "phys": {"name": "الفيزياء", "chapters": 8},
        "bio": {"name": "الاحياء", "chapters": 6},
        "islamic": {"name": "الاسلامية", "chapters": 5},
    }},
    "6th": {"name": "السادس علمي", "subjects": {
        "math": {"name": "الرياضيات", "chapters": 6},
        "arabic": {"name": "العربي", "chapters": 10},
        "english": {"name": "الانكليزي", "chapters": 8},
        "chem": {"name": "الكيمياء", "chapters": 7},
        "phys": {"name": "الفيزياء", "chapters": 8},
        "bio": {"name": "الاحياء", "chapters": 6},
        "islamic": {"name": "الاسلامية", "chapters": 5},
    }},
}

import re

def normalize_q(raw):
    if isinstance(raw, dict):
        return {"q": str(raw.get("q", "")), "options": list(raw.get("options", [])), "answer": int(raw.get("answer", raw.get("correct", 0)))}
    if isinstance(raw, (list, tuple)) and len(raw) == 3:
        return {"q": str(raw[0]), "options": list(raw[1]), "answer": int(raw[2])}
    return {"q": str(raw), "options": ["صح", "خطأ"], "answer": 0}

def chapter_number(key):
    m = re.search(r"\d+", str(key))
    return int(m.group()) if m else 999

def subjects_list(stage):
    return list(QUESTIONS.get(stage, {}).keys())

def chapters_list(stage, subject):
    return sorted(QUESTIONS.get(stage, {}).get(subject, {}).keys(), key=chapter_number)

def main_menu():
    m = InlineKeyboardMarkup(row_width=2)
    for code in ["1st", "2nd", "3rd", "4th", "5th", "6th"]:
        m.add(InlineKeyboardButton(GRADES[code]["name"].strip(), callback_data=f"stage_{code}"))
    return m

def subjects_menu(stage):
    m = InlineKeyboardMarkup(row_width=2)
    for i, name in enumerate(subjects_list(stage)):
        m.add(InlineKeyboardButton(name, callback_data=f"subj_{i}"))
    m.add(InlineKeyboardButton("🔙 رجوع", callback_data="back_main"))
    return m

def chapters_menu(stage, subject):
    m = InlineKeyboardMarkup(row_width=2)
    for i, name in enumerate(chapters_list(stage, subject)):
        m.add(InlineKeyboardButton(name, callback_data=f"ch_{i}"))
    m.add(InlineKeyboardButton("🔙 رجوع", callback_data=f"stage_{stage}"))
    return m

users = {}
try:
    with open("all_users.json") as f:
        all_users = set(json.load(f))
except:
    all_users = set()

def save_users():
    with open("all_users.json", "w") as f:
        json.dump(list(all_users), f)
COLORS = {"gold": (212,175,55), "blue": (30,100,200), "green": (20,160,80), "red": (200,30,50), "purple": (130,50,180)}
def make_certificate(name, subject, score, color_name, chat_id):
    import os, urllib.request
    from PIL import Image, ImageDraw, ImageFont
    import arabic_reshaper
    from bidi.algorithm import get_display

    if not os.path.exists("font.ttf"):
        urllib.request.urlretrieve(
            "https://cdn.jsdelivr.net/fontsource/fonts/amiri@latest/arabic-700-normal.ttf",
            "font.ttf",
        )

    def ar(text):
       return str(text) 

    img = Image.open("certificate.jpeg").convert("RGB")
    d = ImageDraw.Draw(img)
    name_font = ImageFont.truetype("font.ttf", 62)
    small_font = ImageFont.truetype("font.ttf", 40)
    color = (25, 45, 95)
    
   d.text((800, 462), ar(name), font=name_font, fill=color, anchor="mm", direction="rtl", language="ar")
    d.text((1185, 642), ar(subject), font=small_font, fill=color, anchor="mm", direction="rtl", language="ar")
    d.text((840, 642), ar(score), font=small_font, fill=color, anchor="mm", direction="rtl", language="ar")
    path = f"cert_{chat_id}.jpg"
    img.save(path, quality=95)
    return path

def show_question(chat_id):
    u = users[chat_id]
    qs = u.get("qs", [])
    if not qs:
        bot.send_message(chat_id, "هاي المادة بعد ما بيها اسئلة، اختار مادة ثانية ❤️", reply_markup=subjects_menu(u["stage"]))
        return
    if u["q_index"] >= len(qs):
        finish_challenge(chat_id)
        return
    q = qs[u["q_index"]]
    idxs = list(range(len(q["options"])))
    random.shuffle(idxs)
    u["current_map"] = idxs
    m = InlineKeyboardMarkup(row_width=1)
    letters = ["A", "B", "C", "D", "E", "F"]
    for new_i, old_i in enumerate(idxs):
        m.add(InlineKeyboardButton(f"{letters[new_i]} - {q['options'][old_i]}", callback_data=f"ans_{new_i}"))
    m.add(InlineKeyboardButton("⏭️ التالي", callback_data="next_q"))
    m.add(InlineKeyboardButton("🏁 انهاء التحدي", callback_data="finish"))
    bot.send_message(chat_id, f"سؤال {u['q_index']+1} / {len(qs)}\n\n{q['q']}\n\nإجاباتك الصح: {u['correct_count']}", reply_markup=m)

def finish_challenge(chat_id):
    u = users[chat_id]
    total = len(u.get("qs", [])) or 1
    score = round(u.get("correct_count", 0) / total * 100)
    u["score"] = score
    msg = f"🏆 انتهى التحدي\nالطالب: {u.get('name','')}\nالمادة: {u.get('subject','')}\n{u.get('chapter','')}\nالدرجة: {score} / 100"
    if score >= 90:
        msg += "\nممتاز! تستحق شهادة 🏆\nاختار لون الشهادة:"
        m = InlineKeyboardMarkup(row_width=2)
        m.add(InlineKeyboardButton("🟡 ذهبي", callback_data="cert_gold"))
        m.add(InlineKeyboardButton("🔵 ازرق", callback_data="cert_blue"))
        m.add(InlineKeyboardButton("🟢 اخضر", callback_data="cert_green"))
        m.add(InlineKeyboardButton("🔴 احمر", callback_data="cert_red"))
        m.add(InlineKeyboardButton("🟣 بنفسجي", callback_data="cert_purple"))
        bot.send_message(chat_id, msg, reply_markup=m)
    else:
        msg += "\nحاول مرة ثانية، تكدر توصل لـ 90 وتاخذ شهادة 💪"
        bot.send_message(chat_id, msg, reply_markup=main_menu())

@bot.message_handler(commands=['start'])
def start(message):
    all_users.add(message.chat.id)
    save_users()
    users[message.chat.id] = {"step": "name", "score": 0, "q_index": 0, "correct_count": 0}
    bot.send_message(message.chat.id, f"اهلا بيك باكاديمية التحدي 👋\n👥 عدد مستخدمي البوت: {len(all_users)}\n\nشنو اسمك الثلاثي؟")

@bot.message_handler(func=lambda m: m.chat.id in users and users[m.chat.id].get("step") in ["name", "stage_text", "gov"])
def get_info(message):
    u = users[message.chat.id]
    if u["step"] == "name":
        u["name"] = message.text
        u["step"] = "stage_text"
        bot.send_message(message.chat.id, "ما هي مرحلتك؟ مثال: الرابع علمي")
    elif u["step"] == "stage_text":
        u["stage_text"] = message.text
        u["step"] = "gov"
        bot.send_message(message.chat.id, "المحافظة؟")
    elif u["step"] == "gov":
        u["gov"] = message.text
        u["step"] = "done"
        bot.send_message(message.chat.id, f"تمام {u['name']} ✅\nالمرحلة؟: {u['stage_text']}\nالمحافظة: {u['gov']}\n\nاختر الصف 📚", reply_markup=main_menu())

@bot.callback_query_handler(func=lambda call: True)
def handle(call):
    chat_id = call.message.chat.id
    data = call.data
    if chat_id not in users:
        users[chat_id] = {"step": "name", "score": 0, "q_index": 0, "correct_count": 0}
        bot.send_message(chat_id, "دز /start حتى نبدي")
        return
    u = users[chat_id]
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass

    if data.startswith("stage_"):
        u["stage"] = data[6:]
        bot.edit_message_text("اختر المادة 📚", chat_id, call.message.message_id, reply_markup=subjects_menu(u["stage"]))
    elif data == "back_main":
        bot.edit_message_text("اختر الصف 📚", chat_id, call.message.message_id, reply_markup=main_menu())
    elif data.startswith("subj_"):
        subjects = subjects_list(u["stage"])
        u["subject"] = subjects[int(data[5:])]
        bot.edit_message_text("اختر الفصل 📖", chat_id, call.message.message_id, reply_markup=chapters_menu(u["stage"], u["subject"]))
    elif data.startswith("ch_"):
        chapters = chapters_list(u["stage"], u["subject"])
        u["chapter"] = chapters[int(data[3:])]
        raw_qs = QUESTIONS[u["stage"]][u["subject"]][u["chapter"]]
        u["qs"] = [normalize_q(x) for x in raw_qs]
        u["q_index"] = 0
        u["correct_count"] = 0
        u["score"] = 0
        try:
            bot.delete_message(chat_id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(chat_id, f"ابدأ التحدي 🎯\n{u['subject']} - {u['chapter']}")
        show_question(chat_id)
    elif data.startswith("ans_"):
        qs = u.get("qs", [])
        if u["q_index"] >= len(qs):
            return
        chosen_old = u["current_map"][int(data[4:])]
        if chosen_old == qs[u["q_index"]]["answer"]:
            u["correct_count"] += 1
            bot.send_message(chat_id, "✅ الإجابة صحيحة!")
        else:
            bot.send_message(chat_id, "❌ الإجابة خاطئة!")
        u["q_index"] += 1
        try:
            bot.delete_message(chat_id, call.message.message_id)
        except Exception:
            pass
        show_question(chat_id)
    elif data == "next_q":
        u["q_index"] += 1
        try:
            bot.delete_message(chat_id, call.message.message_id)
        except Exception:
            pass
        show_question(chat_id)
    elif data == "finish":
        finish_challenge(chat_id)
    elif data.startswith("cert_"):
        path = make_certificate(u.get("name", "طالب"), u.get("subject", ""), u.get("score", 0), data[5:], chat_id)
        with open(path, "rb") as f:
            bot.send_photo(chat_id, f, caption=f"شهادة {u.get('name','')} 🏆")
        os.remove(path)
        bot.send_message(chat_id, "تبي تكمل تحدي ثاني؟ 🎯", reply_markup=main_menu())

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running!"

def run_bot():
    bot.remove_webhook()
    bot.infinity_polling()

threading.Thread(target=run_bot, daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
