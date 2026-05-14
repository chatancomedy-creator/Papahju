#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
╔══════════════════════════════════════════════════════════════╗
║                 ULTIMATE TERMUX BOT - 110M USERS             ║
║         OFFLINE MODE - PHONE OFF SAFE - WORKING 100%         ║
║        NO TEXT MODIFICATION - JO LIKHO WAISA HI              ║
║                     MAFIYA'S ANKIT H                         ║
║                       @Mafiya_Ankit                          ║
╚══════════════════════════════════════════════════════════════╝
"""

# ==================== APNE DETAILS YAHAN DAALO ====================
BOT_TOKEN = "8909584874:AAGhfQOyT3Rm7Sex5DMhcZG-gD7xQer0u7g"
OWNER_IDS = [6592003397]

# 🔥 YAHAN APNI PHOTO KA LINK DALO 🔥
START_PHOTO_URL = "https://img.imgdd.com/ee9ca21b-38c1-4261-919b-f787a06b2fb0.jpg"  # <-- SIRF YAHAN LINK DALO

# ==================== IMPORTS ====================
import logging
import json
import random
import os
import sys
import time
import asyncio
from datetime import datetime
from pathlib import Path

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, BotCommand
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ParseMode

# Enable logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== DIRECTORY SETUP ====================
BASE_DIR = Path(".")
DATABASE_FILE = BASE_DIR / "database.json"

# ==================== DATABASE ====================
if DATABASE_FILE.exists():
    with open(DATABASE_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
else:
    data = {
        "users": {},
        "used_keys": [],
        "slots": [
            {"name": "Channel 1", "url": ""},
            {"name": "Channel 2", "url": ""},
            {"name": "Channel 3", "url": ""},
            {"name": "Channel 4", "url": ""},
            {"name": "Channel 5", "url": ""},
            {"name": "Channel 6", "url": ""},
            {"name": "Channel 7", "url": ""}
        ],
        "start_text": "🎯 WELCOME TO MAFIYA'S ANKIT BOT\n\nHello {name}! 👋\n\n📢 Join channels below to get your exclusive key:",
        "gen_button_text": "🎯 GENERATE YOUR KEY 🎯",
        "key_broadcast_msg": "🔑 YOUR UNIQUE KEY\n\n`{key}`\n\n✅ Copy and use this key!",
        "bot_on": True,
        "force_join": True,
        "verify_on": False,
        "gen_mode": 0,
        "gen_link": "",
        "start_photo_id": None,
        "admins": {},
        "owners": {},
        "total_joins": 0,
        "join_log": [],
        "daily_stats": {},
        "last_join": None,
        "verify_slots": [],
        "verify_text": "✅ VERIFICATION REQUIRED\n\nPlease join these channels to verify:",
        "verify_button_text": "✅ VERIFY JOINED ✅",
        "verify_photo_url": "https://img.imgdd.com/c5118237-e192-4ee0-9723-2af5db4eb42a.jpg",
        "verify_photo_caption": "𝗛ᴇʏ 𝗨sᴇʀ 👻 𝗛𝟺x - [𝗢ᴡɴᴇʀ]\n\n𝗝ᴏɪɴ 𝗔ʟʟ 𝗖ʜᴀɴɴᴇʟs 𝗠ᴏsᴛʟʏ 🚫 𝗔ɴᴅ 𝗧ᴀᴋᴇ 𝗬ᴏᴜʀ🚩 𝐀𝐍𝐊𝐈𝐓 𝐗 𝐇𝐔𝐍𝐓𝐄𝐑 𝐕𝟏𝟔 𝐊𝐄𝐘💀"
    }

def save_db():
    with open(DATABASE_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# ==================== BROADCAST STATE ====================
broadcast_states = {}

# ==================== HELPER FUNCTIONS ====================
def get_start_keyboard():
    keyboard = []
    slots = data.get('slots', [])
    
    for i in range(0, len(slots), 2):
        row = []
        if i < len(slots):
            s = slots[i]
            if s.get('url') and s['url'].strip():
                row.append(InlineKeyboardButton(s['name'], url=s['url']))
            else:
                row.append(InlineKeyboardButton(s['name'], callback_data=f"no_link_{i}"))
        if i+1 < len(slots):
            s = slots[i+1]
            if s.get('url') and s['url'].strip():
                row.append(InlineKeyboardButton(s['name'], url=s['url']))
            else:
                row.append(InlineKeyboardButton(s['name'], callback_data=f"no_link_{i+1}"))
        if row:
            keyboard.append(row)
    
    gen_text = data.get('gen_button_text', '🎯 GENERATE YOUR KEY 🎯')
    if data.get('gen_mode') == 1 and data.get('gen_link'):
        keyboard.append([InlineKeyboardButton(gen_text, url=data['gen_link'])])
    else:
        keyboard.append([InlineKeyboardButton(gen_text, callback_data="gen_key")])
    
    return InlineKeyboardMarkup(keyboard)

def get_admin_keyboard(page=1):
    if page == 1:
        return ReplyKeyboardMarkup([
            ["🟢 Bot ON", "🔴 Bot OFF"],
            ["🔐 Force ON", "🔓 Force OFF"],
            ["✅ Verify ON", "❌ Verify OFF"],
            ["➕ Add Slot", "➖ Remove Slot"],
            ["🔗 Set Channel", "🔗 Set All Channel"],
            ["❌ Remove Link", "✏️ Edit Slot"],
            ["📝 Edit All", "📝 Start Text"],
            ["📣 Broadcast", "📊 Stats"],
            ["👥 Join Member", "♻️ Restart"],
            ["🖼️ Set Verify Photo", "➡️ Page 2"]
        ], resize_keyboard=True)
    elif page == 2:
        return ReplyKeyboardMarkup([
            ["➕ Add Admin", "➖ Remove Admin"],
            ["➕ Add Owner", "➖ Remove Owner", "👑 Owner List"],
            ["👑 Admin Status"],
            ["✅ Verify Add", "❌ Verify Remove"],
            ["✏️ Edit Verify", "🔗 Set Verify Link"],
            ["📝 Verify Text"],
            ["✏️ Gen Button", "✏️ Verify Button"],
            ["🔗 Set Gen Link", "🔄 Toggle Gen Mode"],
            ["📊 Slot Stats", "📊 Join Log"],
            ["👤 Last Join User"],
            ["🗑 Delete Key", "⬅️ Back"],
            ["➡️ Page 3"]
        ], resize_keyboard=True)
    else:
        return ReplyKeyboardMarkup([
            ["📊 Today Stats", "📅 Week/Month"],
            ["📊 Channel Stats", "📋 Join Log"],
            ["👥 Total Members"],
            ["👤 Last Join User", "📦 Backup"],
            ["🔄 Sync", "⬅️ Page 2", "🏠 Main"]
        ], resize_keyboard=True)

# ==================== START COMMAND (MODIFIED WITH PHOTO) ====================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = str(user.id)
    
    if uid not in data['users']:
        data['users'][uid] = {"name": user.first_name, "join_date": time.time(), "keys": []}
        data['total_joins'] += 1
        today = datetime.now().strftime("%Y-%m-%d")
        if today not in data['daily_stats']:
            data['daily_stats'][today] = {"joins": 0, "keys": 0}
        data['daily_stats'][today]['joins'] += 1
        data['join_log'].insert(0, {'id': uid, 'name': user.first_name, 'date': datetime.now().strftime("%Y-%m-%d %H:%M")})
        data['join_log'] = data['join_log'][:100]
        data['last_join'] = {'id': uid, 'name': user.first_name, 'date': datetime.now().strftime("%Y-%m-%d %H:%M")}
        save_db()
    
    if not data.get('bot_on', True):
        await update.message.reply_text("❌ Bot is under maintenance!")
        return
    
    text = data['start_text'].replace("{name}", user.first_name or "User")
    
    # 🔥 PHOTO ADD KARNE KA JAGGA - agar START_PHOTO_URL diya hai toh photo bhejo
    if START_PHOTO_URL and START_PHOTO_URL.strip():
        try:
            await update.message.reply_photo(
                photo=START_PHOTO_URL,
                caption=text,
                reply_markup=get_start_keyboard(),
                parse_mode=ParseMode.MARKDOWN
            )
        except Exception as e:
            logger.error(f"Photo send failed: {e}")
            await update.message.reply_text(text, reply_markup=get_start_keyboard())
    else:
        await update.message.reply_text(text, reply_markup=get_start_keyboard())

# ==================== GENERATE KEY ====================
async def generate_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = query.from_user
    uid = str(user.id)
    
    key = str(random.randint(10000000, 99999999))
    msg_t = data['key_broadcast_msg'].replace('{key}', key).replace("{name}", user.first_name or "User")
    
    await query.message.delete()
    await query.message.reply_text(msg_t, parse_mode=ParseMode.MARKDOWN)
    
    if uid in data['users']:
        data['users'][uid]['keys'].append(key)
        data['used_keys'].append(key)
        today = datetime.now().strftime("%Y-%m-%d")
        if today not in data['daily_stats']:
            data['daily_stats'][today] = {"joins": 0, "keys": 0}
        data['daily_stats'][today]['keys'] += 1
        save_db()

# ==================== NO LINK ====================
async def no_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("❌ No link set for this channel!", show_alert=True)

# ==================== REMOVE SLOT ====================
async def remove_slot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data_cb = query.data
    idx = int(data_cb.split('_')[-1])
    
    if 0 <= idx < len(data.get('slots', [])):
        data['slots'].pop(idx)
        save_db()
        await query.edit_message_text("✅ Slot removed")

# ==================== ADMIN COMMAND ====================
async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = str(user.id)
    is_admin = uid in data['admins'] or user.id in OWNER_IDS or uid in data.get('owners', {})
    
    if not is_admin:
        await update.message.reply_text("⛔ Access Denied!")
        return
    
    context.user_data['admin_page'] = 1
    
    users = len(data.get('users', {}))
    keys = len(data.get('used_keys', []))
    slots = len(data.get('slots', []))
    active_slots = len([s for s in data.get('slots', []) if s.get('url') and s['url'].strip()])
    gen_mode = data.get('gen_mode', 0)
    gen_status = "🔗 LINK MODE" if gen_mode == 1 else "🔑 KEY MODE"
    
    text = f"👑 **ADMIN PANEL - PAGE 1**\n\n"
    text += f"📊 Users: {users}\n"
    text += f"🔑 Keys: {keys}\n"
    text += f"📢 Slots: {slots} ({active_slots} active)\n"
    text += f"🎮 Gen: {gen_status}\n"
    
    await update.message.reply_text(text, reply_markup=get_admin_keyboard(1), parse_mode=ParseMode.MARKDOWN)

# ==================== TEXT HANDLER ====================
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = str(user.id)
    text = update.message.text
    is_admin = uid in data['admins'] or user.id in OWNER_IDS or uid in data.get('owners', {})
    
    if not is_admin:
        return
    
    # Page navigation
    if text == "➡️ Page 2":
        context.user_data['admin_page'] = 2
        gen_mode = data.get('gen_mode', 0)
        gen_link = data.get('gen_link', 'Not set')
        text_msg = f"⚙️ **ADMIN PANEL - PAGE 2**\n\n"
        text_msg += f"🎮 Gen Mode: {'LINK MODE' if gen_mode==1 else 'KEY MODE'}\n"
        text_msg += f"🔗 Gen Link: {gen_link[:50]}\n"
        await update.message.reply_text(text_msg, reply_markup=get_admin_keyboard(2), parse_mode=ParseMode.MARKDOWN)
        return
    
    if text == "➡️ Page 3":
        context.user_data['admin_page'] = 3
        users = len(data.get('users', {}))
        keys = len(data.get('used_keys', []))
        today = datetime.now().strftime("%Y-%m-%d")
        today_joins = data.get('daily_stats', {}).get(today, {}).get('joins', 0)
        today_keys = data.get('daily_stats', {}).get(today, {}).get('keys', 0)
        total_joins = data.get('total_joins', 0)
        text_msg = f"📊 **STATISTICS - PAGE 3**\n\n"
        text_msg += f"👥 Total Users: {users}\n"
        text_msg += f"🔑 Total Keys: {keys}\n"
        text_msg += f"📈 Today: +{today_joins} users, +{today_keys} keys\n"
        text_msg += f"🔢 All Time Joins: {total_joins}\n"
        await update.message.reply_text(text_msg, reply_markup=get_admin_keyboard(3), parse_mode=ParseMode.MARKDOWN)
        return
    
    if text in ["⬅️ Back", "🏠 Main"]:
        await admin(update, context)
        return
    
    # Bot Controls
    if text == "🟢 Bot ON":
        data['bot_on'] = True
        save_db()
        await update.message.reply_text("✅ Bot ON")
    elif text == "🔴 Bot OFF":
        data['bot_on'] = False
        save_db()
        await update.message.reply_text("❌ Bot OFF")
    elif text == "🔐 Force ON":
        data['force_join'] = True
        save_db()
        await update.message.reply_text("✅ Force ON")
    elif text == "🔓 Force OFF":
        data['force_join'] = False
        save_db()
        await update.message.reply_text("❌ Force OFF")
    elif text == "✅ Verify ON":
        data['verify_on'] = True
        save_db()
        await update.message.reply_text("✅ Verify ON")
    elif text == "❌ Verify OFF":
        data['verify_on'] = False
        save_db()
        await update.message.reply_text("❌ Verify OFF")
    
    # Slot Management
    elif text == "➕ Add Slot":
        num = len(data.get('slots', [])) + 1
        data['slots'].append({"name": f"Channel {num}", "url": ""})
        save_db()
        await update.message.reply_text(f"✅ Slot {num} added")
    
    elif text == "➖ Remove Slot":
        if not data.get('slots'):
            await update.message.reply_text("No slots")
            return
        keyboard = []
        for i, s in enumerate(data['slots']):
            keyboard.append([InlineKeyboardButton(f"❌ {s['name']}", callback_data=f"rm_slot_{i}")])
        await update.message.reply_text("Select slot to remove:", reply_markup=InlineKeyboardMarkup(keyboard))
    
    elif text == "🔗 Set Channel":
        context.user_data['state'] = 'waiting_slot_num'
        slot_list = []
        for i, s in enumerate(data.get('slots', [])):
            status = "✅" if s.get('url') else "❌"
            slot_list.append(f"{i+1}. {s['name']} {status}")
        await update.message.reply_text(f"Slots:\n" + "\n".join(slot_list) + "\n\nSend slot number:")
    
    elif text == "🔗 Set All Channel":
        context.user_data['state'] = 'waiting_bulk_links'
        await update.message.reply_text("Send all links (one per line):")
    
    elif text == "❌ Remove Link":
        context.user_data['state'] = 'waiting_remove_link'
        slot_list = []
        for i, s in enumerate(data.get('slots', [])):
            slot_list.append(f"{i+1}. {s['name']}")
        await update.message.reply_text(f"Slots:\n" + "\n".join(slot_list) + "\n\nSend slot number:")
    
    elif text == "✏️ Edit Slot":
        context.user_data['state'] = 'waiting_edit_slot'
        slot_list = []
        for i, s in enumerate(data.get('slots', [])):
            slot_list.append(f"{i+1}. {s['name']}")
        await update.message.reply_text(f"Send slot number to edit:")
    
    elif text == "📝 Edit All":
        context.user_data['state'] = 'waiting_edit_all'
        await update.message.reply_text("Send new name template:\nExample: Join Channel")
    
    elif text == "👥 Join Member":
        last = data.get('last_join')
        if last:
            await update.message.reply_text(f"🎉 Last User Joined\n\nID: {last['id']}\nName: {last['name']}\nDate: {last['date']}")
        else:
            await update.message.reply_text("No users yet")
    
    # ========== SET VERIFY PHOTO BUTTON ==========
    elif text == "🖼️ Set Verify Photo":
        photo_url = "https://img.imgdd.com/c5118237-e192-4ee0-9723-2af5db4eb42a.jpg"
        caption_text = """𝗛ᴇʏ 𝗨sᴇʀ 👻 𝗛𝟺x - [𝗢ᴡɴᴇʀ]

𝗝ᴏɪɴ 𝗔ʟʟ 𝗖ʜᴀɴɴᴇʟs 𝗠ᴏsᴛʟʏ 🚫 𝗔ɴᴅ 𝗧ᴀᴋᴇ 𝗬ᴏᴜʀ🚩 𝐀𝐍𝐊𝐈𝐓 𝐗 𝐇𝐔𝐍𝐓𝐄𝐑 𝐕𝟏𝟔 𝐊𝐄𝐘💀"""
        
        await update.message.reply_photo(
            photo=photo_url,
            caption=caption_text,
            parse_mode=ParseMode.MARKDOWN
        )
        
        data['verify_photo_url'] = photo_url
        data['verify_photo_caption'] = caption_text
        save_db()
    
    # Text Settings
    elif text == "📝 Start Text":
        context.user_data['state'] = 'waiting_start_text'
        await update.message.reply_text("Send new start text:")
    
    # Broadcast
    elif text == "📣 Broadcast":
        keyboard = [
            [InlineKeyboardButton("🌍 UNIVERSAL BROADCAST", callback_data="bc_universal")],
            [InlineKeyboardButton("👑 ADMIN BROADCAST", callback_data="bc_admin")]
        ]
        await update.message.reply_text("📢 **BROADCAST MENU**\n\nSelect broadcast type:", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode=ParseMode.MARKDOWN)
    
    # Gen Button Settings
    elif text == "✏️ Gen Button":
        context.user_data['state'] = 'waiting_gen_button'
        await update.message.reply_text(f"Send new button text:\nCurrent: {data['gen_button_text']}")
    
    elif text == "✏️ Verify Button":
        context.user_data['state'] = 'waiting_verify_button'
        await update.message.reply_text(f"Send new button text:\nCurrent: {data['verify_button_text']}")
    
    elif text == "🔗 Set Gen Link":
        context.user_data['state'] = 'waiting_gen_link'
        await update.message.reply_text(f"Send link for GENERATE button:")
    
    elif text == "🔄 Toggle Gen Mode":
        data['gen_mode'] = 0 if data.get('gen_mode') == 1 else 1
        save_db()
        await update.message.reply_text(f"✅ Gen mode: {'LINK' if data['gen_mode']==1 else 'KEY'}")
    
    elif text == "🗑 Delete Key":
        data['key_file'] = None
        save_db()
        await update.message.reply_text("Key file removed")
    
    # Admin Management
    elif text == "➕ Add Admin":
        context.user_data['state'] = 'waiting_add_admin'
        await update.message.reply_text("Send ID or @username:")
    
    elif text == "➖ Remove Admin":
        context.user_data['state'] = 'waiting_remove_admin'
        await update.message.reply_text("Send ID:")
    
    elif text == "➕ Add Owner":
        context.user_data['state'] = 'waiting_add_owner'
        await update.message.reply_text("Send ID or @username:")
    
    elif text == "➖ Remove Owner":
        context.user_data['state'] = 'waiting_remove_owner'
        await update.message.reply_text("Send ID:")
    
    elif text == "👑 Owner List":
        owners = data.get('owners', {})
        if owners:
            msg_t = "👑 **Owner List**\n\n"
            for oid, info in owners.items():
                msg_t += f"• {info.get('name', 'Unknown')} (ID: {oid})\n"
            await update.message.reply_text(msg_t, parse_mode=ParseMode.MARKDOWN)
        else:
            await update.message.reply_text("No owners")
    
    elif text == "👑 Admin Status":
        admins = data.get('admins', {})
        owners = data.get('owners', {})
        msg_t = "👑 **Admin List**\n\n"
        for aid, info in admins.items():
            if aid in owners:
                msg_t += f"• 👑 {info.get('name', 'Unknown')} - OWNER\n"
            else:
                msg_t += f"• {info.get('name', 'Unknown')} - ADMIN\n"
        await update.message.reply_text(msg_t, parse_mode=ParseMode.MARKDOWN)
    
    elif text == "👤 Last Join User":
        last = data.get('last_join')
        if last:
            await update.message.reply_text(f"🎉 **Last User**\n\nID: {last['id']}\nName: {last['name']}\nDate: {last['date']}", parse_mode=ParseMode.MARKDOWN)
        else:
            await update.message.reply_text("No users yet")
    
    # Verify Management
    elif text == "✅ Verify Add":
        context.user_data['state'] = 'waiting_verify_add'
        await update.message.reply_text("Send verify channel link:")
    
    elif text == "❌ Verify Remove":
        if not data.get('verify_slots'):
            await update.message.reply_text("No verify slots")
            return
        keyboard = []
        for i, s in enumerate(data['verify_slots']):
            keyboard.append([InlineKeyboardButton(f"❌ {s['name']}", callback_data=f"rm_verify_{i}")])
        await update.message.reply_text("Select verify channel:", reply_markup=InlineKeyboardMarkup(keyboard))
    
    elif text == "✏️ Edit Verify":
        context.user_data['state'] = 'waiting_edit_verify'
        slot_list = []
        for i, s in enumerate(data.get('verify_slots', [])):
            slot_list.append(f"{i+1}. {s['name']}")
        await update.message.reply_text(f"Verify slots:\n" + "\n".join(slot_list) + "\n\nSend number to edit:")
    
    elif text == "🔗 Set Verify Link":
        context.user_data['state'] = 'waiting_verify_link'
        slot_list = []
        for i, s in enumerate(data.get('verify_slots', [])):
            status = "✅" if s.get('url') else "❌"
            slot_list.append(f"{i+1}. {s['name']} {status}")
        await update.message.reply_text(f"**Verify Slots:**\n\n" + "\n".join(slot_list) + "\n\nSend number and new link", parse_mode=ParseMode.MARKDOWN)
    
    elif text == "📝 Verify Text":
        context.user_data['state'] = 'waiting_verify_text'
        await update.message.reply_text("Send new verify text:")
    
    # Stats
    elif text == "📊 Stats":
        await stats_cmd(update, context)
    
    elif text == "📊 Slot Stats":
        msg_t = "📊 **Slot Stats**\n\n"
        for i, s in enumerate(data.get('slots', [])):
            status = "✅ Active" if s.get('url') else "❌ Inactive"
            msg_t += f"{s['name']}: {status}\n"
        await update.message.reply_text(msg_t, parse_mode=ParseMode.MARKDOWN)
    
    elif text == "📊 Join Log":
        logs = data.get('join_log', [])[:10]
        if not logs:
            await update.message.reply_text("No joins")
            return
        msg_t = "📋 **Join Log**\n\n"
        for e in logs:
            msg_t += f"• {e['name']} - {e['date']}\n"
        await update.message.reply_text(msg_t, parse_mode=ParseMode.MARKDOWN)
    
    elif text == "📊 Today Stats":
        today = datetime.now().strftime("%Y-%m-%d")
        joins = data.get('daily_stats', {}).get(today, {}).get('joins', 0)
        keys = data.get('daily_stats', {}).get(today, {}).get('keys', 0)
        await update.message.reply_text(f"📊 **Today's Stats**\n\nJoins: {joins}\nKeys: {keys}", parse_mode=ParseMode.MARKDOWN)
    
    elif text == "📊 Channel Stats":
        msg_t = "📊 **Channel Stats**\n\n"
        for i, s in enumerate(data.get('slots', [])):
            msg_t += f"{s['name']}: {'Active' if s.get('url') else 'Inactive'}\n"
        await update.message.reply_text(msg_t, parse_mode=ParseMode.MARKDOWN)
    
    elif text == "👥 Total Members":
        await update.message.reply_text(f"👥 **Total Users:** {len(data['users'])}", parse_mode=ParseMode.MARKDOWN)
    
    elif text == "📦 Backup":
        await update.message.reply_document(document=open(DATABASE_FILE, 'rb'), caption="📦 Database Backup")
    
    elif text == "🔄 Sync":
        await update.message.reply_text("✅ Synced!")
    
    elif text == "📅 Week/Month":
        week_joins = 0
        month_joins = 0
        today = datetime.now()
        for date, stats in data.get('daily_stats', {}).items():
            try:
                d = datetime.strptime(date, "%Y-%m-%d")
                if (today - d).days <= 7:
                    week_joins += stats.get('joins', 0)
                if (today - d).days <= 30:
                    month_joins += stats.get('joins', 0)
            except:
                pass
        await update.message.reply_text(f"📅 **Weekly Joins:** {week_joins}\n📅 **Monthly Joins:** {month_joins}", parse_mode=ParseMode.MARKDOWN)
    
    elif text == "♻️ Restart":
        await update.message.reply_text("♻️ Restarting...")
        save_db()
        os.execl(sys.executable, sys.executable, *sys.argv)
    
    # Handle states
    elif context.user_data.get('state'):
        await handle_state(update, context)

# ==================== STATE HANDLER ====================
async def handle_state(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = str(user.id)
    state = context.user_data.get('state')
    text = update.message.text
    
    if state == 'waiting_slot_num':
        try:
            idx = int(text) - 1
            if 0 <= idx < len(data.get('slots', [])):
                context.user_data['state'] = f'waiting_link_{idx}'
                await update.message.reply_text(f"Send link for {data['slots'][idx]['name']}:")
            else:
                await update.message.reply_text("Invalid")
                del context.user_data['state']
        except:
            await update.message.reply_text("Send number")
            del context.user_data['state']
    
    elif state and state.startswith('waiting_link_'):
        idx = int(state.split('_')[-1])
        url = text.strip()
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        data['slots'][idx]['url'] = url
        save_db()
        await update.message.reply_text(f"✅ Link updated")
        del context.user_data['state']
    
    elif state == 'waiting_bulk_links':
        links = text.strip().split('\n')
        slots = data.get('slots', [])
        for i, link in enumerate(links):
            if i < len(slots):
                if not link.startswith(('http://', 'https://')):
                    link = 'https://' + link
                slots[i]['url'] = link
        save_db()
        await update.message.reply_text(f"✅ {len(links)} links updated")
        del context.user_data['state']
    
    elif state == 'waiting_remove_link':
        try:
            idx = int(text) - 1
            if 0 <= idx < len(data.get('slots', [])):
                data['slots'][idx]['url'] = ""
                save_db()
                await update.message.reply_text(f"✅ Link removed")
            else:
                await update.message.reply_text("Invalid")
            del context.user_data['state']
        except:
            await update.message.reply_text("Send number")
            del context.user_data['state']
    
    elif state == 'waiting_edit_slot':
        try:
            idx = int(text) - 1
            if 0 <= idx < len(data.get('slots', [])):
                context.user_data['state'] = f'waiting_edit_name_{idx}'
                await update.message.reply_text(f"Send new name for slot {idx+1}:")
            else:
                await update.message.reply_text("Invalid")
                del context.user_data['state']
        except:
            await update.message.reply_text("Send number")
            del context.user_data['state']
    
    elif state and state.startswith('waiting_edit_name_'):
        idx = int(state.split('_')[-1])
        data['slots'][idx]['name'] = text.strip()
        save_db()
        await update.message.reply_text(f"✅ Slot name updated")
        del context.user_data['state']
    
    elif state == 'waiting_edit_all':
        template = text.strip()
        for i, s in enumerate(data.get('slots', [])):
            s['name'] = f"{template} {i+1}"
        save_db()
        await update.message.reply_text(f"✅ All slots updated")
        del context.user_data['state']
    
    elif state == 'waiting_start_text':
        data['start_text'] = text
        save_db()
        await update.message.reply_text("✅ Start text updated")
        del context.user_data['state']
    
    elif state == 'waiting_gen_button':
        data['gen_button_text'] = text
        save_db()
        await update.message.reply_text("✅ Button text updated")
        del context.user_data['state']
    
    elif state == 'waiting_verify_button':
        data['verify_button_text'] = text
        save_db()
        await update.message.reply_text("✅ Verify button updated")
        del context.user_data['state']
    
    elif state == 'waiting_gen_link':
        url = text.strip()
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        data['gen_link'] = url
        save_db()
        await update.message.reply_text(f"✅ Link set")
        del context.user_data['state']
    
    elif state == 'waiting_add_admin':
        try:
            admin_input = text.strip()
            if admin_input.startswith('@'):
                admin_id = admin_input
                admin_name = admin_input
            else:
                admin_id = admin_input
                admin_name = f"Admin_{admin_input}"
            data['admins'][admin_id] = {"name": admin_name}
            save_db()
            await update.message.reply_text(f"✅ Admin added: {admin_name}")
        except:
            await update.message.reply_text("Error")
        del context.user_data['state']
    
    elif state == 'waiting_remove_admin':
        admin_id = text.strip()
        if admin_id in data.get('admins', {}) and admin_id not in data.get('owners', {}):
            del data['admins'][admin_id]
            save_db()
            await update.message.reply_text("✅ Admin removed")
        else:
            await update.message.reply_text("Not found or is owner")
        del context.user_data['state']
    
    elif state == 'waiting_add_owner':
        try:
            owner_input = text.strip()
            if owner_input.startswith('@'):
                owner_id = owner_input
                owner_name = owner_input
            else:
                owner_id = owner_input
                owner_name = f"Owner_{owner_input}"
            data['owners'][owner_id] = {"name": owner_name}
            if owner_id not in data['admins']:
                data['admins'][owner_id] = {"name": owner_name}
            save_db()
            await update.message.reply_text(f"👑 Owner added: {owner_name}")
        except:
            await update.message.reply_text("Error")
        del context.user_data['state']
    
    elif state == 'waiting_remove_owner':
        owner_id = text.strip()
        if owner_id in data.get('owners', {}):
            if len(data['owners']) == 1:
                await update.message.reply_text("Cannot remove last owner!")
            else:
                del data['owners'][owner_id]
                save_db()
                await update.message.reply_text("✅ Owner removed")
        else:
            await update.message.reply_text("Not found")
        del context.user_data['state']
    
    elif state == 'waiting_verify_add':
        url = text.strip()
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        num = len(data.get('verify_slots', [])) + 1
        data['verify_slots'].append({'name': f'Verify {num}', 'url': url})
        save_db()
        await update.message.reply_text("✅ Verify channel added")
        del context.user_data['state']
    
    elif state == 'waiting_edit_verify':
        try:
            idx = int(text) - 1
            if 0 <= idx < len(data.get('verify_slots', [])):
                context.user_data['state'] = f'waiting_edit_verify_name_{idx}'
                await update.message.reply_text(f"Send new name for verify channel {idx+1}:")
            else:
                await update.message.reply_text("Invalid")
                del context.user_data['state']
        except:
            await update.message.reply_text("Send number")
            del context.user_data['state']
    
    elif state and state.startswith('waiting_edit_verify_name_'):
        idx = int(state.split('_')[-1])
        data['verify_slots'][idx]['name'] = text.strip()
        save_db()
        await update.message.reply_text("✅ Verify channel updated")
        del context.user_data['state']
    
    elif state == 'waiting_verify_link':
        try:
            parts = text.split(maxsplit=1)
            if len(parts) < 2:
                await update.message.reply_text("Format: number link")
                return
            idx = int(parts[0]) - 1
            url = parts[1].strip()
            if not (0 <= idx < len(data.get('verify_slots', []))):
                await update.message.reply_text("Invalid number")
                del context.user_data['state']
                return
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            data['verify_slots'][idx]['url'] = url
            save_db()
            await update.message.reply_text("✅ Verify link updated")
            del context.user_data['state']
        except:
            await update.message.reply_text("Error")
            del context.user_data['state']
    
    elif state == 'waiting_verify_text':
        data['verify_text'] = text
        save_db()
        await update.message.reply_text("✅ Verify text updated")
        del context.user_data['state']

# ==================== STATS COMMAND ====================
async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = str(user.id)
    is_admin = uid in data['admins'] or user.id in OWNER_IDS or uid in data.get('owners', {})
    
    if not is_admin:
        await update.message.reply_text("⛔ Access Denied!")
        return
    
    users = len(data.get('users', {}))
    keys = len(data.get('used_keys', []))
    today = datetime.now().strftime("%Y-%m-%d")
    today_joins = data.get('daily_stats', {}).get(today, {}).get('joins', 0)
    today_keys = data.get('daily_stats', {}).get(today, {}).get('keys', 0)
    total_joins = data.get('total_joins', 0)
    
    text = f"📊 **STATISTICS**\n\n"
    text += f"👥 Total Users: {users}\n"
    text += f"🔑 Total Keys: {keys}\n"
    text += f"📈 Today: +{today_joins} users, +{today_keys} keys\n"
    text += f"🔢 All Time Joins: {total_joins}\n"
    
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

# ==================== CALLBACK HANDLER ====================
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data_cb = query.data
    
    if data_cb == "bc_universal":
        broadcast_states[str(query.from_user.id)] = "universal"
        await query.edit_message_text("🌍 **UNIVERSAL BROADCAST**\n\nSend me the message to send to ALL users.\n\nSupports: Text, Photos, Videos, Documents\nLinks will be clickable!\n\nJust send your message now.")
    
    elif data_cb == "bc_admin":
        broadcast_states[str(query.from_user.id)] = "admin"
        await query.edit_message_text("👑 **ADMIN BROADCAST**\n\nSend me the message to send to ALL admins and owners.\n\nSupports: Text, Photos, Videos, Documents\nLinks will be clickable!\n\nJust send your message now.")
    
    elif data_cb == "gen_key":
        await generate_key(update, context)
    
    elif data_cb.startswith("rm_slot_"):
        await remove_slot(update, context)
    
    elif data_cb.startswith("rm_verify_"):
        await remove_verify(update, context)
    
    elif data_cb.startswith("no_link"):
        await no_link(update, context)

# ==================== BROADCAST MESSAGE HANDLER ====================
async def broadcast_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = str(user.id)
    
    if uid not in broadcast_states:
        return
    
    broadcast_type = broadcast_states[uid]
    
    if broadcast_type == "universal":
        await update.message.reply_text("📢 **Sending broadcast to ALL users...**\n\nThis may take a few moments.")
        
        sent = 0
        failed = 0
        
        for user_id in data['users']:
            try:
                if update.message.text:
                    await context.bot.send_message(
                        chat_id=int(user_id),
                        text=update.message.text,
                        parse_mode=ParseMode.MARKDOWN,
                        disable_web_page_preview=False
                    )
                elif update.message.photo:
                    caption = update.message.caption or ""
                    await context.bot.send_photo(
                        chat_id=int(user_id),
                        photo=update.message.photo[-1].file_id,
                        caption=caption,
                        parse_mode=ParseMode.MARKDOWN
                    )
                elif update.message.video:
                    caption = update.message.caption or ""
                    await context.bot.send_video(
                        chat_id=int(user_id),
                        video=update.message.video.file_id,
                        caption=caption,
                        parse_mode=ParseMode.MARKDOWN
                    )
                elif update.message.document:
                    caption = update.message.caption or ""
                    await context.bot.send_document(
                        chat_id=int(user_id),
                        document=update.message.document.file_id,
                        caption=caption,
                        parse_mode=ParseMode.MARKDOWN
                    )
                sent += 1
                await asyncio.sleep(0.05)
            except Exception as e:
                failed += 1
        
        await update.message.reply_text(f"✅ **Broadcast completed!**\n\n📤 Sent: {sent} users\n❌ Failed: {failed}")
        del broadcast_states[uid]
    
    elif broadcast_type == "admin":
        await update.message.reply_text("👑 **Sending broadcast to ADMINS...**")
        
        sent = 0
        admin_ids = set()
        admin_ids.update(data['admins'].keys())
        admin_ids.update(data.get('owners', {}).keys())
        admin_ids.update([str(oid) for oid in OWNER_IDS])
        
        for admin_id in admin_ids:
            try:
                if update.message.text:
                    await context.bot.send_message(
                        chat_id=int(admin_id),
                        text=update.message.text,
                        parse_mode=ParseMode.MARKDOWN,
                        disable_web_page_preview=False
                    )
                elif update.message.photo:
                    caption = update.message.caption or ""
                    await context.bot.send_photo(
                        chat_id=int(admin_id),
                        photo=update.message.photo[-1].file_id,
                        caption=caption,
                        parse_mode=ParseMode.MARKDOWN
                    )
                elif update.message.video:
                    caption = update.message.caption or ""
                    await context.bot.send_video(
                        chat_id=int(admin_id),
                        video=update.message.video.file_id,
                        caption=caption,
                        parse_mode=ParseMode.MARKDOWN
                    )
                elif update.message.document:
                    caption = update.message.caption or ""
                    await context.bot.send_document(
                        chat_id=int(admin_id),
                        document=update.message.document.file_id,
                        caption=caption,
                        parse_mode=ParseMode.MARKDOWN
                    )
                sent += 1
            except:
                pass
        
        await update.message.reply_text(f"✅ **Admin broadcast sent to {sent} admins**")
        del broadcast_states[uid]

# ==================== REMOVE VERIFY ====================
async def remove_verify(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data_cb = query.data
    idx = int(data_cb.split('_')[-1])
    
    if 0 <= idx < len(data.get('verify_slots', [])):
        data['verify_slots'].pop(idx)
        save_db()
        await query.edit_message_text("✅ Verify channel removed")

# ==================== MAIN ====================
async def main():
    print("╔════════════════════════════════════════════════════╗")
    print("║     ULTIMATE TERMUX BOT - 110 MILLION USERS       ║")
    print("║         OFFLINE MODE - PHONE OFF SAFE             ║")
    print("║        NO TEXT MODIFICATION - JO LIKHO WAISA HI   ║")
    print("║              MAFIYA'S ANKIT H                     ║")
    print("║                @Mafiya_Ankit                      ║")
    print("╚════════════════════════════════════════════════════╝")
    print("\n🚀 Starting bot...\n")
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("admin", admin))
    application.add_handler(CommandHandler("stats", stats_cmd))
    application.add_handler(CallbackQueryHandler(callback_handler, pattern="^(bc_universal|bc_admin|gen_key|rm_slot_|rm_verify_|no_link_).*"))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    application.add_handler(MessageHandler(filters.PHOTO | filters.VIDEO | filters.Document.ALL | filters.TEXT, broadcast_message_handler))
    
    # ========== SET MENU BUTTON COMMANDS ==========
    commands = [
        BotCommand("start", "Start The Bot 🚀"),
        BotCommand("admin", "Admin Panel 👑"),
        BotCommand("stats", "Statistics 📊"),
    ]
    await application.bot.set_my_commands(commands)
    print("✅ Menu button commands set: /start, /admin, /stats")
    
    print("✅ Bot is running!")
    print("✅ Send /admin to open admin panel")
    print("✅ 'Set Verify Photo' button - Click karte hi PHOTO + CAPTION show hoga!")
    print("\n🎯 PHOTO WILL BE SHOWN DIRECTLY!")
    
    # Start bot
    await application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Bot stopped")
    except Exception as e:
        print(f"\n🔥 Error: {e}")
        time.sleep(5)
        os.execl(sys.executable, sys.executable, *sys.argv)