from telethon import TelegramClient, events, Button
import json

api_id = 39232602      # ضع هنا API ID من my.telegram.org
api_hash = '035bc651b727e8ad536a26920e786208'  # ضع هنا API HASH
bot_token = "7878811865:AAFaKMtzPEmQU9ekpyTcqzToQY1CjsVvkl0"


client = TelegramClient("control_bot", api_id, api_hash).start(bot_token=bot_token)

def load_json(filename):
    with open(filename, "r") as f:
        return json.load(f)

def save_json(filename, data):
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)

@client.on(events.NewMessage(pattern="/menu"))
async def show_menu(event):
    buttons = [
        [Button.inline("➕ إضافة رسالة", b"add_msg")],
        [Button.inline("📋 عرض الرسائل", b"list_msg")],
        [Button.inline("🗑️ حذف رسالة", b"del_msg")],
        [Button.inline("➕ إضافة مجموعة", b"add_grp")],
        [Button.inline("📋 عرض المجموعات", b"list_grp")],
        [Button.inline("🗑️ حذف مجموعة", b"del_grp")],
        [Button.inline("⏱️ تعديل زمن الإرسال", b"edit_interval")],
        [Button.inline("⚙️ عرض الإعدادات", b"show_config")],
        [Button.inline("🚀 تشغيل الإرسال التلقائي", b"start_sending")],

        [Button.inline("🚀 تشغيل مرة واحدة", b"start_once")],
        [Button.inline("🔁 تشغيل دوري", b"start_loop")],
        [Button.inline("🛑 إيقاف الإرسال", b"stop_sending")]
    ]
    await event.respond("📌 اختر العملية:", buttons=buttons)

@client.on(events.CallbackQuery)
async def handle_buttons(event):
    msg_data = load_json("messages.json")
    cfg_data = load_json("config.json")

    # إضافة رسالة
    if event.data == b"add_msg":
        await event.respond("✏️ أرسل نص الرسالة الجديدة:")
        @client.on(events.NewMessage(from_users=event.sender_id))
        async def receive_msg(e):
            msg_data["messages"].append(e.message.message)
            save_json("messages.json", msg_data)
            await e.respond(f"✅ أضيفت الرسالة رقم {len(msg_data['messages'])}")
            client.remove_event_handler(receive_msg)

    # عرض الرسائل
    elif event.data == b"list_msg":
        if not msg_data["messages"]:
            await event.respond("📭 لا توجد رسائل.")
        else:
            reply = "\n".join([f"{i+1}. {msg}" for i, msg in enumerate(msg_data["messages"])])
            await event.respond(f"📋 الرسائل:\n{reply}")

    # حذف رسالة
    elif event.data == b"del_msg":
        if not msg_data["messages"]:
            await event.respond("📭 لا توجد رسائل.")
        else:
            buttons = [[Button.inline(f"❌ حذف {i+1}", f"delmsg_{i}".encode())] for i in range(len(msg_data["messages"]))]
            await event.respond("🗑️ اختر الرسالة:", buttons=buttons)

    elif event.data.startswith(b"delmsg_"):
        i = int(event.data.decode().split("_")[1])
        deleted = msg_data["messages"].pop(i)
        save_json("messages.json", msg_data)
        await event.respond(f"🗑️ تم حذف:\n{deleted}")

    # إضافة مجموعة
    elif event.data == b"add_grp":
        await event.respond("✏️ أرسل معرف المجموعة (مثل @group1):")
        @client.on(events.NewMessage(from_users=event.sender_id))
        async def receive_grp(e):
            cfg_data["groups"].append(e.message.message)
            save_json("config.json", cfg_data)
            await e.respond(f"✅ أضيفت المجموعة رقم {len(cfg_data['groups'])}")
            client.remove_event_handler(receive_grp)

    # عرض المجموعات
    elif event.data == b"list_grp":
        if not cfg_data["groups"]:
            await event.respond("📭 لا توجد مجموعات.")
        else:
            reply = "\n".join([f"{i+1}. {grp}" for i, grp in enumerate(cfg_data["groups"])])
            await event.respond(f"📋 المجموعات:\n{reply}")

    # حذف مجموعة
    elif event.data == b"del_grp":
        if not cfg_data["groups"]:
            await event.respond("📭 لا توجد مجموعات.")
        else:
            buttons = [[Button.inline(f"❌ حذف {i+1}", f"delgrp_{i}".encode())] for i in range(len(cfg_data["groups"]))]
            await event.respond("🗑️ اختر المجموعة:", buttons=buttons)

    elif event.data.startswith(b"delgrp_"):
        i = int(event.data.decode().split("_")[1])
        deleted = cfg_data["groups"].pop(i)
        save_json("config.json", cfg_data)
        await event.respond(f"🗑️ تم حذف:\n{deleted}")

    # تعديل زمن الإرسال
    elif event.data == b"edit_interval":
        await event.respond(f"⏱️ الزمن الحالي: {cfg_data['interval']} ثانية.\n✏️ أرسل الزمن الجديد:")
        @client.on(events.NewMessage(from_users=event.sender_id))
        async def receive_interval(e):
            try:
                cfg_data["interval"] = int(e.message.message)
                save_json("config.json", cfg_data)
                await e.respond(f"✅ تم التحديث إلى {cfg_data['interval']} ثانية.")
            except:
                await e.respond("❌ يرجى إدخال رقم صحيح.")
            client.remove_event_handler(receive_interval)

    # عرض الإعدادات
    elif event.data == b"show_config":
        reply = f"📋 عدد المجموعات: {len(cfg_data['groups'])}\n📋 عدد الرسائل: {len(msg_data['messages'])}\n⏱️ زمن الإرسال: {cfg_data['interval']} ثانية"
        await event.respond(reply)

    # تشغيل مرة واحدة
    elif event.data == b"start_once":
        save_json("trigger.json", {"run": True, "mode": "once"})
        await event.respond("🚀 تم تفعيل الإرسال مرة واحدة.")

    # تشغيل دوري
    elif event.data == b"start_loop":
        save_json("trigger.json", {"run": True, "mode": "loop"})
        await event.respond("🔁 تم تفعيل الإرسال الدوري.")

    # إيقاف الإرسال
    elif event.data == b"stop_sending":
        save_json("trigger.json", {"run": False, "mode": "loop"})
        await event.respond("🛑 تم إيقاف الإرسال.")

client.run_until_disconnected()