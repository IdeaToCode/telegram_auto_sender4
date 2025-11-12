from telethon.sync import TelegramClient
import random
import json
import time

api_id =36635643# ضع هنا API ID من my.telegram.org
api_hash = '7674795b817666bf3b937e124d276ed4'  # ضع هنا API HASH

def load_config():
    with open("config.json", "r") as f:
        return json.load(f)

def load_messages():
    with open("messages.json", "r") as f:
        return json.load(f)

def check_trigger():
    try:
        with open("trigger.json", "r") as f:
            return json.load(f).get("run", False)
    except:
        return False

def load_json(filename):
    with open(filename, "r") as f:
        return json.load(f)

def send_all():
    config = load_json("config.json")
    messages = load_json("messages.json")["messages"]
    with TelegramClient("session", api_id, api_hash) as client:
        for group in config["groups"]:
            for msg in messages:
                random_number = random.randint(100, 999)
                full_msg = f"{random_number} {msg}"  # الرقم في أول الرسالة
                client.send_message(group, full_msg)
                print(f"✅ أُرسلت إلى {group}: {msg}")
                time.sleep(config["interval"])
        print("✅ تم الإرسال لجميع المجموعات.")

while True:
    trigger = load_json("trigger.json")
    if trigger.get("run", False):
        print("🚀 بدء الإرسال...")
        send_all()
        if trigger.get("mode") == "once":
            trigger["run"] = False
            with open("trigger.json", "w") as f:
                json.dump(trigger, f)
            print("🛑 تم الإرسال مرة واحدة، وتم إيقاف التشغيل.")
        else:
            print("⏸️ انتظار قبل الدورة التالية...")
              # زمن التكرار
    else:
        print("⏸️ في وضع الانتظار...")
        time.sleep(15)