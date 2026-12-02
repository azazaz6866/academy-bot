from questions import QUESTIONS_REAL as QUESTIONS
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask
import threading, random, os
from PIL import Image, ImageDraw

TOKEN = "9233469023:AAFjJrHrFohR2XKPcWL7MhmZx54BF9q_NhE"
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

def Q(q, a,b,c,d, correct):
    return {"q": q, "options": [a,b,c,d], "correct": correct}

users = {}
COLORS = {"gold": (212,175,55), "blue": (30,100,200), "green": (20,160,80), "red": (200,30,50), "purple": (130,50,180)}
def make_certificate(name, subject, score, color_name):
    color = COLORS.get(color_name, COLORS["gold"])
    img = Image.new("RGB", (1000, 650), (255,255,255))
    d = ImageDraw.Draw(img)
    d.rectangle([20,20,980,630], outline=color, width=8)
    d.rectangle([40,40,960,610], outline=color, width=2)
    d.text((500, 90), "شهادة تفوق", fill=color, anchor="mm")
    d.text((500, 200), f"الطالب: {name}", fill=(0,0,0), anchor="mm")
    d.text((500, 300), f"المادة: {subject}", fill=(0,0,0), anchor="mm")
    d.text((500, 400), f"الدرجة: {score} / 100", fill=color, anchor="mm")
    d.text((500, 520), "ممتاز! استمر بالتفوق", fill=(100,100,100), anchor="mm")
    path = f"cert_{score}.png"
    img.save(path)
    return path

def main_menu():
    m = InlineKeyboardMarkup(row_width=2)
    m.add(
        InlineKeyboardButton("الأول متوسط", callback_data="stage_1st"),
        InlineKeyboardButton("الثاني متوسط", callback_data="stage_2nd"),
        InlineKeyboardButton("الثالث متوسط", callback_data="stage_3rd"),
        InlineKeyboardButton("الرابع علمي", callback_data="stage_4th"),
        InlineKeyboardButton("الخامس علمي", callback_data="stage_5th"),
        InlineKeyboardButton("السادس علمي", callback_data="stage_6th"),
    )
    return m
def normalize_q(raw):
    # صيغة القاموس القديمة
    if isinstance(raw, dict):
        return raw
    # صيغة التوبل: (السؤال، الخيارات، الجواب) أو (الجواب، الخيارات)
    if isinstance(raw, (list, tuple)):
        if len(raw) == 3:
            return {"q": str(raw[0]), "options": list(raw[1]), "answer": int(raw[2])}
        if len(raw) == 2:
            # إذا الأول رقم والثاني خيارات -> الجواب هو الأول
            if str(raw[0]).strip().isdigit() and isinstance(raw[1], list):
                return {"q": "اختر الإجابة الصحيحة:", "options": list(raw[1]), "answer": int(raw[0])}
            # إذا الأول سؤال والثاني خيارات -> الجواب 0 مؤقتاً
            return {"q": str(raw[0]), "options": list(raw[1]), "answer": 0}
    return {"q": str(raw), "options": ["صح", "خطأ"], "answer": 0}
def subjects_menu(stage):
    m = InlineKeyboardMarkup(row_width=2)
    for k, v in GRADES[stage]["subjects"].items():
        m.add(InlineKeyboardButton(v["name"], callback_data=f"subj_{k}"))
    m.add(InlineKeyboardButton("🔙 رجوع", callback_data="back_main"))
    return m

def show_question(chat_id):
    u = users[chat_id]
    subj_name = GRADES[u["stage"]]["subjects"][u["subject"]]["name"]
    print("DEBUG STAGE:", u["stage"], "SUBJ:", subj_name, "AVAILABLE:", list(QUESTIONS.get(u["stage"], {}).keys()))
    subj_qs = QUESTIONS.get(u["stage"], {}).get(subj_name, {})
    ch_num = str(u.get("chapter", "1")).strip()
    qs = []
    for k, v in subj_qs.items():
        if ch_num in k:
            qs = v
            break
    qs = [normalize_q(x) for x in qs]
    if not qs:
        bot.send_message(chat_id, "هاي المادة بعد ما بيها اسئلة، اختار مادة ثانية ❤️", reply_markup=subjects_menu(u['stage']))
        return
    if u["q_index"] >= len(qs):
        return finish_challenge(chat_id)
    q = qs[u["q_index"]]
    m = InlineKeyboardMarkup(row_width=1)
    idxs = list(range(4))
    random.shuffle(idxs)
    u["current_map"] = idxs
    for new_i, old_i in enumerate(idxs):
        m.add(InlineKeyboardButton(f"{['A','B','C','D'][new_i]} - {q['options'][old_i]}", callback_data=f"ans_{new_i}"))
    m.add(InlineKeyboardButton("⏭️ التالي", callback_data="next_q"))
    m.add(InlineKeyboardButton("🏁 انهاء التحدي", callback_data="finish"))
    bot.send_message(chat_id, f"سؤال {u['q_index']+1} / 20\n\n{q['q']}\n\nدرجتك: {u['score']}", reply_markup=m)

@bot.message_handler(commands=['start'])
def start(message):
    users[message.chat.id] = {"step": "name", "score": 0, "q_index": 0}
    bot.send_message(message.chat.id, "اهلا بيك باكاديمية التحدي  🎓\n\nما هو اسمك الثلاثي؟")

@bot.message_handler(func=lambda m: m.chat.id in users and users[m.chat.id].get("step") in ["name","stage","gov"])
def get_info(message):
    u = users[message.chat.id]
    if u["step"] == "name":
        u["name"] = message.text; u["step"] = "stage"
        bot.send_message(message.chat.id, "ما هي مرحلتك؟ مثال: الرابع علمي")
    elif u["step"] == "stage":
        u["stage"]=message.text
        u["step"]="gov"
        bot.send_message(message.chat.id, "محافظتك؟")
    elif u["step"] == "gov":
        u["gov"] = message.text; u["step"] = "done"
        bot.send_message(message.chat.id, f"تمام {u['name']} ✅\nمرحلتك: {u['stage']}\nمحافظتك: {u['gov']}", reply_markup=main_menu())
@bot.callback_query_handler(func=lambda call: True)
def handle(call):
    chat_id = call.message.chat.id
    data = call.data
    if chat_id not in users:
        users[chat_id] = {"step": "name", "score": 0, "q_index": 0}
        bot.send_message(chat_id, "دز /start حتى نبدي"); return
    u = users[chat_id]
    if data.startswith("stage_"):
        stage = data[6:]
        u["stage"] = stage
        bot.edit_message_text("اختر المادة 📚", call.message.chat.id, call.message.message_id, reply_markup=subjects_menu(stage))
        return
    if data == "back_main":
        bot.edit_message_text("اختر الصف 📚", call.message.chat.id, call.message.message_id, reply_markup=main_menu())
        return
    if data.startswith("sub"):
        u["subject"] = data[4:].lstrip("_")
        m = InlineKeyboardMarkup(row_width=2)
        for i in range(GRADES[u["stage"]]["subjects"][u["subject"]]["chapters"]):
            m.add(InlineKeyboardButton(f"الفصل {i+1}", callback_data=f"ch_{i}"))
        m.add(InlineKeyboardButton("رجوع", callback_data="back_main"))
        bot.edit_message_text("اختر الفصل", chat_id, call.message.message_id, reply_markup=m)
        if data.startswith("ch_"):
            u["chapter"] = int(data[3:]); u["q_index"] = 0; u["score"] = 0
            bot.delete_message(chat_id, call.message.message_id)
            bot.send_message(chat_id, "ابدأ التحدي")
        show_question(chat_id)
if data.startswith("ans_"):
        chosen_new = int(data[4:])
        _subj_qs = QUESTIONS.get(u["stage"], {}).get(GRADES[u["stage"]]["subjects"][u["subject"]]["name"], {})
        _qs = next((v for k, v in _subj_qs.items() if str(u.get("chapter","")) in k), [])
        _qs = [normalize_q(x) for x in _qs]
        correct_old = _qs[u["q_index"]]["answer"]
        chosen_old = u["current_map"][chosen_new]
        if chosen_old == correct_old:
            u["score"] += 5; bot.answer_callback_query(call.id, "✅ الإجابة صحيحة!")
        if chosen_old != correct_old:
            bot.answer_callback_query(call.id, "❌ الإجابة خاطئة!")
        u["q_index"] += 1
        bot.delete_message(chat_id, call.message.message_id)
        show_question(chat_id)
    elif data == "next_q":
        u["q_index"] += 1
        bot.delete_message(chat_id, call.message.message_id)
        show_question(chat_id)
    elif data == "finish":
        finish_challenge(chat_id)
    elif data == "back_main":
        bot.edit_message_text("اختار المادة 👇", chat_id, call.message.message_id, reply_markup=main_menu())
    elif data.startswith("cert_"):
        color = data[5:]
        path = make_certificate(u.get("name","طالب"), GRADES[u["stage"]]["subjects"][u["subject"]]["name"], u["score"], color)
        with open(path, "rb") as f:
                  bot.send_photo(chat_id, f, caption=f"مبروك {u['name']} 🎉\nدرجتك {u['score']} / 100")
                  os.remove(path)
                  bot.send_message(chat_id, "تبي تكمل تحدي ثاني؟ اختار مادة 👇", reply_markup=main_menu())

def finish_challenge(chat_id):
    u = users[chat_id]; score = u["score"]
    msg = f"🏆 انتهى التحدي\nالطالب: {u.get('name','')}\nالمادة: {GRADES[u['stage']]['subjects'][u['subject']]['name']}\nالفصل: {u['chapter']+1}"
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

app = Flask(__name__)
@app.route('/')
def home(): return "Bot is running!"
def run_bot(): bot.polling(none_stop=True)
threading.Thread(target=run_bot).start()
if __name__ == "__main__": app.run(host="0.0.0.0", port=10000)
