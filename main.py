import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters, ConversationHandler
from config import BOT_TOKEN, ADMIN_IDS
from database import init_db, add_user, add_history, get_history, get_stats
from likes_api import send_likes

# Conversation states
UID, REGION = range(2)
BROADCAST = 10

REGIONS = ["IND", "BD", "PK", "BR", "ID", "SG", "TH", "TW", "VN", "ME", "US", "EU"]

# ---- Render Keep Alive Web Server ----
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"RGX Bot is Alive! ✅")
    def log_message(self, format, *args):
        return

def run_web_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), Handler)
    print(f"Web Server Running on Port {port}")
    server.serve_forever()

def main_menu(is_admin=False):
    keyboard = [
        [InlineKeyboardButton("❤️ Send Likes", callback_data="send_likes")],
        [InlineKeyboardButton("🌍 Select Region", callback_data="select_region")],
        [InlineKeyboardButton("👤 My Profile", callback_data="profile")],
        [InlineKeyboardButton("📜 History", callback_data="history")],
        [InlineKeyboardButton("📊 Stats", callback_data="stats")],
        [InlineKeyboardButton("❓ How To Use", callback_data="howto")],
    ]
    if is_admin:
        keyboard.append([InlineKeyboardButton("🛠 Admin Panel", callback_data="admin")])
    return InlineKeyboardMarkup(keyboard)

def admin_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👥 Total Users", callback_data="admin_users")],
        [InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")],
        [InlineKeyboardButton("🔧 Maintenance ON/OFF", callback_data="admin_maint")],
        [InlineKeyboardButton("📡 API Status", callback_data="admin_api")],
        [InlineKeyboardButton("⬅️ Back", callback_data="back_home")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    add_user(user.id, user.username, user.first_name)
    is_admin = user.id in ADMIN_IDS
    text = f"""🔥 **RGX FREE FIRE LIKES BOT** 🔥

Hello {user.first_name} 👋
Welcome to RGX Bot!

UID + Region diye Free Fire Likes pathao, 100% Working.

Niche theke option select koro:"""
    if update.message:
        await update.message.reply_text(text, reply_markup=main_menu(is_admin), parse_mode="Markdown")
    else:
        await update.callback_query.edit_message_text(text, reply_markup=main_menu(is_admin), parse_mode="Markdown")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    user = update.effective_user
    is_admin = user.id in ADMIN_IDS

    if q.data == "back_home":
        await start(update, context)
    elif q.data == "send_likes":
        await q.edit_message_text("🎯 **Send Likes**\n\nTomar Free Fire UID pathao:\nExample: `2345678901`", parse_mode="Markdown")
        return UID
    elif q.data == "select_region":
        kb = [[InlineKeyboardButton(r, callback_data=f"region_{r}") for r in REGIONS[i:i+3]] for i in range(0, len(REGIONS), 3)]
        kb.append([InlineKeyboardButton("⬅️ Back", callback_data="back_home")])
        await q.edit_message_text("🌍 **Region Select Koro:**", reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")
    elif q.data.startswith("region_"):
        region = q.data.split("_")[1]
        context.user_data["region"] = region
        await q.edit_message_text(f"✅ Region set: **{region}**\n\nEkhon Send Likes e click kore UID dao.", parse_mode="Markdown", reply_markup=main_menu(is_admin))
    elif q.data == "profile":
        await q.edit_message_text(f"👤 **My Profile**\n\nID: `{user.id}`\nName: {user.first_name}\nUsername: @{user.username}\nRegion: {context.user_data.get('region','Not Set')}", parse_mode="Markdown", reply_markup=main_menu(is_admin))
    elif q.data == "history":
        rows = get_history(user.id)
        if not rows:
            txt = "📜 Kono history nai."
        else:
            txt = "📜 **Last 10 History:**\n\n"
            for r in rows:
                txt += f"UID: {r[0]} | {r[1]} | {r[2]} ➡️ {r[3]} | {r[4]}\n"
        await q.edit_message_text(txt, parse_mode="Markdown", reply_markup=main_menu(is_admin))
    elif q.data == "stats":
        u, t, s = get_stats()
        await q.edit_message_text(f"📊 **Bot Stats**\n\n👥 Total Users: {u}\n📩 Total Requests: {t}\n✅ Success: {s}", parse_mode="Markdown", reply_markup=main_menu(is_admin))
    elif q.data == "howto":
        await q.edit_message_text("❓ **How To Use:**\n\n1. Region select koro (BD)\n2. Send Likes e click koro\n3. UID dao\n4. 5-10 min wait koro\n5. Game e giye likes check koro\n\n⚠️ Ek UID te 24h e 1 bar e use koro.", parse_mode="Markdown", reply_markup=main_menu(is_admin))
    elif q.data == "admin":
        if not is_admin:
            await q.edit_message_text("❌ Tumi Admin na!", reply_markup=main_menu(False))
            return
        await q.edit_message_text("🛠 **Admin Panel**", reply_markup=admin_menu(), parse_mode="Markdown")
    elif q.data == "admin_users":
        u, t, s = get_stats()
        await q.edit_message_text(f"👥 Total Users: {u}\n📩 Requests: {t}\n✅ Success: {s}", reply_markup=admin_menu())
    elif q.data == "admin_api":
        await q.edit_message_text("📡 API Status: Checking...\n\nAPI URL set ache. Test korar jonno ekta UID diye try koro.", reply_markup=admin_menu())
    elif q.data == "admin_broadcast":
        await q.edit_message_text("📢 Broadcast message pathao:")
        return BROADCAST
    elif q.data == "admin_maint":
        await q.edit_message_text("🔧 Maintenance mode toggle - ekhono implement kora baki", reply_markup=admin_menu())

async def get_uid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.text.strip()
    if not uid.isdigit():
        await update.message.reply_text("❌ Valid UID dao, sudhu number!")
        return UID
    context.user_data["uid"] = uid
    region = context.user_data.get("region", "BD")
    await update.message.reply_text(f"⏳ Processing...\nUID: {uid}\nRegion: {region}\n\nLike pathano hocche, ektu wait koro...")
    result = await send_likes(uid, region)
    add_history(update.effective_user.id, uid, region, result["before"], result["after"], result["status"])
    if result["status"] == "Success":
        await update.message.reply_text(f"✅ **SUCCESS!**\n\nUID: `{uid}`\nRegion: {region}\nPlayer: {result.get('player','Unknown')}\nBefore: {result['before']}\nAfter: {result['after']}\nAdded: {result['after']-result['before']} Likes ❤️", parse_mode="Markdown", reply_markup=main_menu(update.effective_user.id in ADMIN_IDS))
    else:
        await update.message.reply_text(f"❌ Failed! Pore abar try koro.\nError: {result['raw']}", reply_markup=main_menu(update.effective_user.id in ADMIN_IDS))
    return ConversationHandler.END

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    import sqlite3
    conn = sqlite3.connect("rgx.db")
    users = conn.execute("SELECT user_id FROM users").fetchall()
    conn.close()
    count = 0
    for (uid,) in users:
        try:
            await context.bot.send_message(uid, f"📢 **RGX BROADCAST**\n\n{update.message.text}", parse_mode="Markdown")
            count += 1
        except:
            pass
    await update.message.reply_text(f"✅ Broadcast done to {count} users!")
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Cancelled.", reply_markup=main_menu(update.effective_user.id in ADMIN_IDS))
    return ConversationHandler.END

def main():
    init_db()
    # Render er jonno Web Server alada thread e chalao
    threading.Thread(target=run_web_server, daemon=True).start()
    
    app = Application.builder().token(BOT_TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler, pattern="^send_likes$")],
        states={
            UID: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_uid)],
            BROADCAST: [MessageHandler(filters.TEXT & ~filters.COMMAND, broadcast)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        allow_reentry=True
    )
    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(button_handler))
    print("RGX Bot Running...")
    app.run_polling()

if __name__ == "__main__":
    main()
