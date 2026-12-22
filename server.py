import os
import json
import time
import threading
from flask import Flask, request, jsonify
from flask_cors import CORS
import telebot

app = Flask(__name__)
CORS(app)

CONFIG_FILE = "bots_config.json"
DEFAULT_BOTS = [
  {
    "id": "bot_1797921360300_lm13",
    "label": "ASGARD Cyber info",
    "token": "8647846478:AAFMsMV60EDAOgq-VaCYDrSIHRKQe3QOiqo",
    "admin_chat_ids": [
      "5463189708"
    ],
    "channel_id": "-1006096873920",
    "support_username": "asgardx5",
    "maintenance_mode": false,
    "maintenance_msg": "🛠️ Server Maintenance Break! Bot abhi update ho raha hai. Thodi der baad try karein."
  }
]

running_bots = {}
bot_configs = {}

def load_configs():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return DEFAULT_BOTS

def save_configs(data):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def start_single_bot(cfg):
    token = (cfg.get("token") or "").strip()
    if not token or ":" not in token:
        return
    bot_configs[token] = cfg
    if token in running_bots:
        return

    bot = telebot.TeleBot(token, threaded=True)
    running_bots[token] = bot

    @bot.message_handler(func=lambda m: True)
    def handle_all(message):
        live_cfg = bot_configs.get(token, cfg)
        text = (message.text or "").strip()

        if live_cfg.get("maintenance_mode"):
            bot.send_message(message.chat.id, live_cfg.get("maintenance_msg", "🛠️ Maintenance Break!"))
            return

        if text.startswith("/start"):
            bot.reply_to(message, f"🚀 {live_cfg.get('label', 'Bot')} is LIVE 24/7!\n🆘 Support: @{live_cfg.get('support_username', 'admin')}")
        elif text == "/admin":
            admins = [str(x) for x in live_cfg.get("admin_chat_ids", [])]
            if str(message.chat.id) in admins:
                bot.reply_to(message, f"👑 Admin Panel Access Granted!\nTotal Admins: {len(admins)}/5")
            else:
                bot.reply_to(message, "⛔ Access Denied! Only authorized admins can use /admin.")
        elif text == "/support":
            bot.reply_to(message, f"🆘 Support: @{live_cfg.get('support_username', 'admin')}")
        elif text == "/status":
            bot.reply_to(message, f"🟢 {live_cfg.get('label', 'Bot')} is LIVE 24/7 on Railway!")
        else:
            bot.reply_to(message, f"✅ Received: {text}")

    def runner():
        while True:
            try:
                bot.infinity_polling(timeout=20, long_polling_timeout=20)
            except Exception as e:
                print(f"[BOT ERROR] {e}")
                time.sleep(5)

    threading.Thread(target=runner, daemon=True).start()

@app.route("/", methods=["GET"])
def health():
    return jsonify({"ok": True, "status": "24/7 Multi-Bot Server Running", "active_bots": len(running_bots)})

@app.route("/api/sync", methods=["POST"])
def api_sync():
    data = request.get_json(silent=True) or {}
    incoming = data.get("bots", [])
    if isinstance(incoming, list):
        save_configs(incoming)
        for cfg in incoming:
            start_single_bot(cfg)
    return jsonify({"ok": True, "active_bots": len(running_bots)})

if __name__ == "__main__":
    for item in load_configs():
        start_single_bot(item)
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
