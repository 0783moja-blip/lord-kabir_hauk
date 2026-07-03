import os
import threading
from flask import Flask, request, jsonify, render_template_string
import telebot
from telebot import types

app = Flask(__name__)

# ─── تنظیمات اختصاصی لورد کبیر ───
LORD_KABIR_TELEGRAM = "TAK_AWAR_001" 
active_bots = {}

# کدهای کامل قالب سایت هکری سرخ با تگ LORD KABIR
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LORD KABIR | هک و ساخت ربات</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; font-family: Tahoma, sans-serif; }
        body { background: #0a0000; color: #fff; overflow-x: hidden; padding-bottom: 60px; }
        
      .hero {
            height: 50vh; width: 100%;
            background: linear-gradient(rgba(0, 0, 0, 0.85), rgba(20, 0, 0, 0.95)), 
                        url('https://i.ibb.co/RG2tV8kL/hacker-lord-kabir.jpg') no-repeat center center/cover;
            display: flex; flex-direction: column; align-items: center; justify-content: center;
            border-bottom: 3px solid #ff0000; text-align: center;
        }
      .hero h1 { display:none; } /* چون تو عکس نوشته LORD KABIR */
      .hero p { font-size: 1.3rem; color: #ff9999; text-shadow: 0 0 10px #000; }

      .container { max-width: 800px; margin: -50px auto 50px auto; padding: 20px; position: relative; z-index: 10; }
      .order-box { background: #140101; border: 2px solid #ff0000; box-shadow: 0 0 25px rgba(255, 0, 0, 0.3); padding: 30px; border-radius: 8px; }
        h2 { color: #ff0000; margin-bottom: 20px; border-right: 4px solid #ff0000; padding-right: 10px; font-size: 1.5rem; }
        
        label { display: block; margin: 15px 0 5px; color: #ff9999; font-weight: bold; }
        input, textarea, select { width: 100%; padding: 14px; background: #0f0000; border: 1px solid #550000; color: #fff; border-radius: 4px; margin-bottom: 10px; font-size: 1rem; }
        input:focus, textarea:focus { outline: none; border-color: #ff0000; box-shadow: 0 0 15px #ff0000; }
        
        button { background: #ff0000; color: #fff; padding: 15px; border: none; border-radius: 4px; cursor: pointer; font-weight: bold; font-size: 1.2rem; width: 100%; transition: 0.3s; margin-top: 15px; }
        button:hover { background: #b30000; box-shadow: 0 0 20px #ff0000; }

      .chat-widget { position: fixed; bottom: 20px; left: 20px; width: 340px; height: 420px; background: #140101; border: 2px solid #ff0000; border-radius: 8px; display: flex; flex-direction: column; box-shadow: 0 0 25px rgba(255, 0, 0, 0.4); z-index: 1000; }
      .chat-header { background: #ff0000; color: #fff; padding: 12px; font-weight: bold; text-align: center; font-size: 0.95rem; }
      .chat-messages { flex: 1; padding: 15px; overflow-y: auto; background: #080000; font-size: 0.9rem; }
      .chat-input-area { display: flex; padding: 10px; background: #140101; border-top: 1px solid #330000; }
      .chat-input-area input { flex: 1; margin: 0; border-radius: 4px 0 0 4px; padding: 10px; }
      .chat-input-area button { width: auto; margin: 0; border-radius: 0 4px 4px 0; padding: 0 20px; font-size: 1rem; }
        
      .status-msg { margin-top: 15px; padding: 10px; border-radius: 4px; text-align: center; display: none; }
      .success { background: #003300; border: 1px solid #00ff00; color: #00ff00; }
      .error { background: #330000; border: 1px solid #ff0000; color: #ff0000; }
        @media(max-width: 768px){.chat-widget{width: 90%; left: 5%;}}
    </style>
</head>
<body>

    <div class="hero">
        <h1>LORD KABIR</h1>
        <p>سیستم فوق پیشرفته هکری ساخت خودکار ربات تلگرام</p>
    </div>

    <div class="container">
        <div class="order-box">
            <h2>پنل صدور فرمان ساخت ربات</h2>
            
            <label>نوع فرمایش شما چیست؟</label>
            <select id="project-type" onchange="toggleFields()">
                <option value="bot">ساخت ربات تلگرام پیشرفته (اتوماتیک)</option>
                <option value="site">فرمایش ساخت سایت اختصاصی با تگ LORD KABIR</option>
            </select>

            <label>توضیحات و دستورات شما:</label>
            <textarea id="details" rows="4" placeholder="جزئیات و امکاناتی که می‌خواهید را بنویسید..."></textarea>

            <div id="bot-fields">
                <label>توکن ربات تلگرام خریدار (Bot Token):</label>
                <input type="text" id="bot-token" placeholder="مثال: 123456789:ABCdefGhIJKlmNoPQ...">

                <label>آیدی کانال عضویت اجباری (با @ شروع شود):</label>
                <input type="text" id="bot-channel" placeholder="مثال: @KABIR_CH">

                <label>آیدی عددی یا یوزرنیم صاحب ربات (مدیر):</label>
                <input type="text" id="bot-owner" placeholder="مثال: 123456789">
            </div>

            <button onclick="processOrder()">شروع ساخت فوری پروژه</button>
            <div id="status-box" class="status-msg"></div>
        </div>
    </div>

    <div class="chat-widget">
        <div class="chat-header">اتاق چت آنلاین LORD KABIR</div>
        <div class="chat-messages" id="chat-box">
            <p style="color: #ff6666; text-align: center; font-size: 0.85rem;">سیستم چت فعال است. فرمایشات خود را آنلاین بگویید.</p>
        </div>
        <div class="chat-input-area">
            <input type="text" id="chat-msg" placeholder="پیامی بنویسید...">
            <button onclick="sendChat()">ارسال</button>
        </div>
    </div>

    <script>
        function toggleFields() {
            const type = document.getElementById('project-type').value;
            document.getElementById('bot-fields').style.display = (type === 'bot')? 'block' : 'none';
        }

        function processOrder() {
            const type = document.getElementById('project-type').value;
            const details = document.getElementById('details').value;
            const token = document.getElementById('bot-token').value;
            const channel = document.getElementById('bot-channel').value;
            const owner = document.getElementById('bot-owner').value;
            const statusBox = document.getElementById('status-box');

            statusBox.style.display = "block";
            statusBox.className = "status-msg";
            statusBox.innerHTML = "در حال پردازش هسته ربات و اتصال به سرور تلگرام...";

            if (type === 'bot' &&!token) {
                statusBox.className = "status-msg error";
                statusBox.innerHTML = "خطا: برای ساخت ربات وارد کردن توکن الزامی است!";
                return;
            }

            fetch('/create-bot', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ type, details, token, channel, owner })
            })
          .then(res => res.json())
          .then(data => {
                if (data.success) {
                    statusBox.className = "status-msg success";
                    statusBox.innerHTML = data.message;
                } else {
                    statusBox.className = "status-msg error";
                    statusBox.innerHTML = "خطا در راه اندازی: " + data.message;
                }
            })
          .catch(() => {
                statusBox.className = "status-msg error";
                statusBox.innerHTML = "اتصال با سرور برقرار نشد.";
            });
        }

        function sendChat() {
            const input = document.getElementById('chat-msg');
            if(input.value.trim()!== "") {
                const chatBox = document.getElementById('chat-box');
                chatBox.innerHTML += `<p style='margin:6px 0; color:#fff;'><b>کاربر:</b> ${input.value}</p>`;
                
                setTimeout(() => {
                    chatBox.innerHTML += `<p style='margin:6px 0; color:#ff3333;'><b>پشتیبانی لورد کبیر:</b> فرمایش شما دریافت شد.</p>`;
                    chatBox.scrollTop = chatBox.scrollHeight;
                }, 1000);

                input.value = "";
                chatBox.scrollTop = chatBox.scrollHeight;
            }
        }
        toggleFields();
    </script>
</body>
</html>
"""

def run_telegram_bot(token, channel, owner_id, user_demands):
    try:
        bot = telebot.TeleBot(token)
        
        @bot.message_handler(commands=['start'])
        def start_command(message):
            user_id = message.from_user.id
            
            if channel:
                try:
                    chat_member = bot.get_chat_member(chat_id=channel, user_id=user_id)
                    if chat_member.status in ['left', 'kicked']:
                        bot.send_message(message.chat.id, f"❌ برای استفاده از این ربات ابتدا باید عضو کانال زیر شوید:\n{channel}")
                        return
                except Exception:
                    pass

            markup = types.InlineKeyboardMarkup(row_width=1)
            kabir_button = types.InlineKeyboardButton(text="⚡ ارتباط با سازنده ربات (لورد کبیر)", url=f"https://t.me/{LORD_KABIR_TELEGRAM}")
            markup.add(kabir_button)
            
            welcome_text = (
                "👑 سازنده این ربات: نایت لورد کبیر (LORD KABIR)\n"
                "───────────────────\n"
                f"به ربات خود خوش آمدید!\n\n"
                f"📌 فرمایش پردازش شده شما برای ربات:\n {user_demands}"
            )
            bot.send_message(message.chat.id, welcome_text, reply_markup=markup)

        @bot.message_handler(func=lambda message: True)
        def echo_all(message):
            bot.reply_to(message, f"این ربات توسط LORD KABIR تنظیم شده است.\nدستور شما اجرا شد: {message.text}")

        bot.infinity_polling()
    except Exception as e:
        print(f"Bot Error: {e}")

@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route("/create-bot", methods=["POST"])
def create_bot():
    data = request.get_json()
    bot_type = data.get('type')
    token = data.get('token')
    channel = data.get('channel')
    owner = data.get('owner')
    details = data.get('details')

    if bot_type == 'bot':
        if not token:
            return jsonify({"success": False, "message": "توکن ربات الزامی است."})
        
        if token in active_bots:
            return jsonify({"success": True, "message": "✅ این ربات قبلا روشن است!"})
        
        thread = threading.Thread(target=run_telegram_bot, args=(token, channel, owner, details))
        thread.daemon = True
        thread.start()
        active_bots[token] = True
        
        return jsonify({"success": True, "message": "✅ هسته ربات روشن شد! به رباتتون تو تلگرام پیام بدید."})
    
    if bot_type == 'site':
        return jsonify({"success": True, "message": "✅ برای سایت، فایل HTML آماده دانلود میشه."})

    return jsonify({"success": False, "message": "نوع پروژه نامعتبر است."})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
