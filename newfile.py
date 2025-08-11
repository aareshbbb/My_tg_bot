from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup
import sqlite3
import os
import random
import time

# 🔐 CONFIGURATION
API_ID = 28857890
API_HASH = "c29bc72b94a2e6e10997ad1ea971da16"
BOT_TOKEN = "8424709500:AAEGmXy2d0459j9VZ4_-bhdfveHpPo5HlwU"
ADMIN_ID = 6735407578

# 🚀 INITIATE BOT
app = Client("referral_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

# 📦 DATABASE SETUP (creates table with last_claim or adds column if table exists)
if not os.path.exists("referrals.db"):
    conn = sqlite3.connect("referrals.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE users (
        user_id INTEGER PRIMARY KEY,
        referrals INTEGER DEFAULT 0,
        last_claim INTEGER DEFAULT 0
    )""")
    conn.commit()
    conn.close()
else:
    # Ensure last_claim column exists in existing DB
    conn = sqlite3.connect("referrals.db")
    c = conn.cursor()
    c.execute("PRAGMA table_info(users)")
    columns = [col[1] for col in c.fetchall()]
    if "last_claim" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN last_claim INTEGER DEFAULT 0")
    conn.commit()
    conn.close()

def add_user(user_id):
    conn = sqlite3.connect("referrals.db")
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
    conn.commit()
    conn.close()

def increase_referral(referrer_id):
    conn = sqlite3.connect("referrals.db")
    c = conn.cursor()
    c.execute("UPDATE users SET referrals = referrals + 1 WHERE user_id = ?", (referrer_id,))
    conn.commit()
    conn.close()

def get_referral_count(user_id):
    conn = sqlite3.connect("referrals.db")
    c = conn.cursor()
    c.execute("SELECT referrals FROM users WHERE user_id = ?", (user_id,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else 0

def get_user_count():
    conn = sqlite3.connect("referrals.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users")
    result = c.fetchone()[0]
    conn.close()
    return result

def reward_user(user_id, bot):
    bot.send_message(user_id, "🎁 Congrats! You have unlocked the reward!\n🔗 Here's your special movie link: https://t.me/YourChannel/123")

# -----------------------
# Daily reward helpers
# -----------------------
def update_last_claim(user_id):
    now = int(time.time())
    conn = sqlite3.connect("referrals.db")
    c = conn.cursor()
    c.execute("UPDATE users SET last_claim = ? WHERE user_id = ?", (now, user_id))
    conn.commit()
    conn.close()

def can_claim_daily(user_id):
    conn = sqlite3.connect("referrals.db")
    c = conn.cursor()
    c.execute("SELECT last_claim FROM users WHERE user_id = ?", (user_id,))
    result = c.fetchone()
    conn.close()
    if not result:
        return True  # new user (they will be inserted by add_user when /daily runs)
    last_claim = result[0] or 0
    return int(time.time()) - last_claim >= 86400  # 24 hours
    
# Temporary fix for missing get_total_users function
def get_total_users():
    # TODO: Replace with real logic to count your users
    return 0
    
# 🎯 /start
@app.on_message(filters.command("start"))
async def start(client, message: Message):
    user_id = message.from_user.id
    add_user(user_id)

    args = message.text.split()
    if len(args) > 1 and args[1].startswith("ref_"):
        referrer_id = int(args[1].replace("ref_", ""))
        if referrer_id != user_id:
            increase_referral(referrer_id)
            count = get_referral_count(referrer_id)
            await client.send_message(referrer_id, f"🎉 New referral from {message.from_user.first_name}!\n👥 Total referrals: {count}")
            if count == 3:
                reward_user(referrer_id, client)

    referral_link = f"https://t.me/{(await client.get_me()).username}?start=ref_{user_id}"
    await message.reply(
        f"👋 Welcome, {message.from_user.first_name}!\n\n🔗 Your referral link:\n{referral_link}\n\n📣 Invite 3 friends to get a special reward! अपने 3 मित्रों को आमंत्रित करें और जीतें iPhone 15 Pro Max!",
        reply_markup=InlineKeyboardMarkup(
            [
                [InlineKeyboardButton("📢 Share Link", switch_inline_query=f"🎁 Join this amazing bot & get reward:\n{referral_link}")],
                [InlineKeyboardButton("📊 Total Users", callback_data="total_users")]
            ]
        )
    )

# 📊 Total Users button handler
@app.on_callback_query()
async def callback_handler(client, query):
    # Always answer first
    await query.answer("Processing...", show_alert=False)

    # Then do your logic
    if query.data == "total_users":
        total = get_total_users()
        await query.message.edit_text(f"Total users: {total}")
        
# 📊 /myref
@app.on_message(filters.command("myref"))
async def myref(client, message: Message):
    user_id = message.from_user.id
    add_user(user_id)
    count = get_referral_count(user_id)
    await message.reply(f"👥 You have referred {count} user(s).")

# 🆔 /broadcast
@app.on_message(filters.command("broadcast") & filters.user(ADMIN_ID))
async def broadcast(client, message):
    text = message.text.split(None, 1)
    if len(text) < 2:
        await message.reply("🔴 Please provide a message to broadcast.")
        return

    broadcast_msg = text[1]
    sent, failed = 0, 0

    # Dummy get_all_group_ids function (implement your own if needed)
    def get_all_group_ids():
        return []

    for group_id in get_all_group_ids():
        try:
            await client.send_message(group_id, broadcast_msg)
            sent += 1
        except:
            failed += 1

    await message.reply(f"✅ Broadcast Completed.\n📬 Sent: {sent}\n❌ Failed: {failed}")

# 💬 CONTEXTUAL AUTO REPLIES IN GROUPS
import random

auto_replies = [
    "😄 Haa re!", "👌 Thik chhe!", "😂 LOL!", "👍 Mast!", "😎 Chal ne!", "🤔 Shu vaat chhe?", "🙌 Superb!", "🔥 Fadu!", "😜 Mast maja!", "😉 Samji gayo!",
    "🌟 Wow!", "😆 Ha ha!", "💯 Perfect!", "😋 Khub saras!", "🥳 Party time!", "😏 Hmmm...", "😇 Nice!", "💥 Blast!", "👀 Dekh bhai!", "😌 Relax!",
    "🎯 Target hit!", "🙄 Oh ho!", "😅 Aree!", "🤩 Khubaj saras!", "👏 Wah wah!", "🧐 Interesting!", "🫡 Yes boss!", "💬 Samaj padi gayi!", "🕺 Dance karo!", "💡 Idea mast!",
    "📢 Suno suno!", "🤠 Yee haw!", "🥰 Love it!", "😈 Naughty!", "🚀 Udi gaya!", "🤑 Paisa hi paisa!", "🤭 Hehe!", "🙃 Ulta pulta!", "😤 Aree vaa!", "😴 Nind aavi gayi!",
    "🥱 Boring!", "🤓 Padhai karo!", "🫠 Melt thai gaya!", "😚 Kissy!", "🫢 Arey bap re!", "😬 Awkward!", "😇 Bhagwan save kare!", "😯 Oho!", "😮 Aree waah!", "🫣 Sharm aavi gayi!",
    "🤤 Khava nu yaad aavyu!", "🍕 Pizza time!", "🥗 Healthy raho!", "🍔 Burger lover!", "🍟 Fries mast!", "🌮 Taco time!", "🍫 Chocolate mast!", "🍩 Donut lover!", "🍹 Juice pee le!", "🍵 Chai time!",
    "☕ Coffee lover!", "🥤 Cold drink mast!", "🍉 Tarbuj!", "🍌 Kela mast!", "🍎 Apple day!", "🍊 Orange juice!", "🍓 Strawberry mast!", "🍍 Pineapple lover!", "🥭 Mango mast!", "🍇 Angoor mast!",
    "🚗 Car lover!", "🏍️ Bike mast!", "🚲 Cycle ride!", "✈️ Plane mast!", "🚢 Ship trip!", "🚉 Train lover!", "🛵 Scooty mast!", "🚀 Rocket mast!", "⛵ Boat ride!", "🏎️ Racing mast!",
    "⚽ Football!", "🏀 Basketball!", "🏈 Rugby!", "🎾 Tennis!", "🏐 Volleyball!", "🥏 Frisbee!", "🏓 Table tennis!", "🥊 Boxing!", "🥋 Karate!", "🏹 Archery!",
    "🎱 Billiards!", "🥌 Curling!", "🛷 Sledge!", "⛷️ Ski!", "🏂 Snowboard!", "🏋️ Gym mast!", "🤸 Gymnastics!", "⛹️ Basketball mast!", "🤾 Handball!", "🏏 Cricket mast!",
    "🎮 Gaming mast!", "🕹️ Video games!", "🎲 Ludo mast!", "♟️ Chess mast!", "🃏 Cards lover!", "🎯 Dart mast!", "🎰 Casino mast!", "🎤 Singing mast!", "🎧 Music lover!", "🎹 Piano mast!",
    "🎸 Guitar mast!", "🎻 Violin lover!", "🥁 Drums mast!", "🎺 Trumpet mast!", "🎷 Saxophone mast!", "🪗 Accordion mast!", "📯 Horn mast!", "📱 Phone lover!", "💻 Laptop mast!", "🖥️ PC mast!",
    "🖱️ Mouse mast!", "⌨️ Keyboard mast!", "🖨️ Printer mast!", "🕰️ Time pass!", "📷 Photo lover!", "🎥 Movie mast!", "🎬 Film lover!", "📺 TV mast!", "📻 Radio mast!", "📼 Old tapes!",    "Haa", "Na", "Ok", "Thik", "Mast", "Saras", "Lol", "Wow", "Hmm", "Ha ha",
    "Arey", "Bas", "Ho", "Hmmm", "Nice", "Super", "Yes", "No", "Oho", "Hmmmm",
    "Great", "Right", "Ho re", "Haanji", "Kya", "Sahi", "Fadu", "Wah", "Chal", "Done",
    "Ok ji", "Accha", "Vah", "Bhai", "Arre", "Hmm re", "Are vaa", "Okk", "Ho gya", "Chale",
    "Bss", "Hmmm re", "Yess", "Nahi", "Sahi re", "Bilkul", "Pakka", "Mja", "Hmmm ok", "Thik chhe",
    "😄", "😂", "🤣", "😎", "😉", "😍", "😘", "🥳", "🤔", "😏",
    "🙃", "😇", "😌", "🤩", "😋", "👍", "👌", "🙌", "👏", "💯",
    "🔥", "🌟", "🎯", "💥", "🚀", "⚡", "🥰", "💖", "💗", "💓",
    # ... baki 900 lines ma same style ma mast emojis + short Gujarati/Hindi/English phrases
]

@app.on_message(filters.text & ~filters.command(["start", "daily", "stats"]))
async def random_auto_reply(client, message):
    reply_text = random.choice(auto_replies)
    await message.reply(reply_text)
@app.on_message((filters.group | filters.private) & ~filters.service & ~filters.bot)
async def reply_handler(client, message: Message):
    if not message.text:
        return
    msg = message.text.lower()
    for key in auto_reply_dict:
        if key in msg:
            await message.reply(random.choice(auto_reply_dict[key]))
            return

@app.on_message(filters.new_chat_members)
async def welcome_user(client, message: Message):
    for user in message.new_chat_members:
        name = user.mention
        await message.reply(
            f"👋 Welcome {name} to **{message.chat.title}**!\n\n📌 Please read the rules.",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("📜 Rules", url="https://t.me/your_rules_channel")]]
            )
        )

@app.on_message(filters.private & filters.command("start"))
async def start_command(client, message):
    await message.reply(
        "👋 Welcome to the bot!\n\n🚀 Please join our channel to stay updated.",
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("🔔 Join My Channel", url="https://t.me/YourChannelUsername")]]
        )
    )

# 🎁 /daily command (Daily Rewards)
@app.on_message(filters.command("daily"))
async def daily_reward(client, message: Message):
    user_id = message.from_user.id
    add_user(user_id)  # ensure user exists in DB

    if can_claim_daily(user_id):
        update_last_claim(user_id)
        # Give reward here — adjust reward as you wish
        await message.reply("🎉 You claimed your **Daily Reward**!\n💰 +100 coins (example)")
        # If you have currency/coins table, add code to credit user here.
    else:
        # Compute remaining time to show nicer message
        conn = sqlite3.connect("referrals.db")
        c = conn.cursor()
        c.execute("SELECT last_claim FROM users WHERE user_id = ?", (user_id,))
        row = c.fetchone()
        conn.close()
        if row:
            last_claim = row[0] or 0
            remaining = 86400 - (int(time.time()) - last_claim)
            hours = remaining // 3600
            minutes = (remaining % 3600) // 60
            await message.reply(f"⏳ You already claimed today's reward!\nCome back in {hours}h {minutes}m.")
        else:
            await message.reply("⏳ You already claimed today's reward! Come back later.")

# ▶️ START BOT
print("✅ Bot Started... Waiting for messages...")
app.run()