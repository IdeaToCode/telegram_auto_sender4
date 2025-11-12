from flask import Flask
from threading import Thread
import os

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def run_control_bot():
    os.system("python3 control_bot.py")

def run_sender_bot():
    os.system("python3 sender.py")

Thread(target=run_web).start()
Thread(target=run_control_bot).start()
Thread(target=run_sender_bot).start()