import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# ================= ការកំណត់ព័ត៌មានសំខាន់ៗ (សូមកែប្រែត្រង់នេះ) =================
TOKEN = "ដាក់_BOT_TOKEN_របស់អ្នកនៅទីនេះ"
ADMIN_ID = 123456789  # ដាក់លេខ Telegram ID របស់អ្នក (ជាលេខសុទ្ធ)
BANK_INFO = "ABA: 000 123 456 (SOK SAN)\nWing: 012 345 678"

# បញ្ជីរឿងដែលត្រូវលក់ (អាចបន្ថែម m3, m4... បានតាមចិត្ត)
MOVIES = {
    "m1": {
        "title": "🎬 រឿងទី ១៖ អាថ៌កំបាំងកោះមរណៈ",
        "price": "$2.00",
        "type": "link",  # ដាក់ "video" បើចង់ផ្ញើជាវីដេអូផ្ទាល់ ឬ "link" បើចង់ផ្ញើជា Link Channel
        "content": "https://t.me/+YourPrivateChannelLink1", # ដាក់ Link ឬ File ID វីដេអូ
    },
    "m2": {
        "title": "🎬 រឿងទី ២៖ អ្នកប្រយុទ្ធឆ្លងភព",
        "price": "$3.00",
        "type": "video",
        "content": "BAACAgUAAxkBAAIB...", # ឧទាហរណ៍ File ID របស់វីដេអូ
    },
}
# =====================================================================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

# ១. ពាក្យបញ្ជា /start សម្រាប់ស្វាគមន៍ភ្ញៀវ
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = []
    for key, movie in MOVIES.items():
        btn_text = f"{movie['title']} - {movie['price']}"
        keyboard.append([InlineKeyboardButton(btn_text, callback_data=f"select_{key}")])

    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "👋 **សូមស្វាគមន៍មកកាន់ហាងលក់រឿង VIP!**\n\n"
        "សូមជ្រើសរើសរឿងដែលអ្នកចង់ទិញខាងក្រោម៖",
        reply_markup=reply_markup,
        parse_mode="Markdown",
    )

# ២. ពាក្យបញ្ជា /myid ដើម្បីមើលលេខ Telegram ID របស់ខ្លួនឯង
async def get_my_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    await update.message.reply_text(f"លេខ Telegram ID របស់អ្នកគឺ៖ `{user_id}`", parse_mode="Markdown")

# ៣. ពេលភ្ញៀវចុចលើប៊ូតុងផ្សេងៗ
async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # ករណីភ្ញៀវជ្រើសរើសរឿង
    if data.startswith("select_"):
        movie_id = data.replace("select_", "")
        movie = MOVIES.get(movie_id)
        if not movie:
            return

        # រក្សាទុកថាតើភ្ញៀវកំពុងចង់ទិញរឿងមួយណា
        context.user_data["pending_movie"] = movie_id

        keyboard = [[InlineKeyboardButton("🔙 ត្រឡប់ក្រោយ", callback_data="back_to_menu")]]
        await query.edit_message_text(
            text=(
                f"អ្នកបានជ្រើសរើស៖ **{movie['title']}**\n"
                f"តម្លៃត្រូវបង់៖ **{movie['price']}**\n\n"
                f"💳 **ព័ត៌មានបង់ប្រាក់៖**\n`{BANK_INFO}`\n\n"
                f"📸 **របៀបទទួលរឿង៖** បន្ទាប់ពីបាញ់ប្រាក់រួច សូមផ្ញើ **រូបភាពវិក្កយបត្រ (Screenshot)** ចូលមកក្នុងឆាតនេះផ្ទាល់!"
            ),
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown",
        )

    # ករណីភ្ញៀវចុចត្រឡប់ក្រោយ
    elif data == "back_to_menu":
        keyboard = []
        for key, movie in MOVIES.items():
            btn_text = f"{movie['title']} - {movie['price']}"
            keyboard.append([InlineKeyboardButton(btn_text, callback_data=f"select_{key}")])

        await query.edit_message_text(
            "សូមជ្រើសរើសរឿងដែលអ្នកចង់ទិញខាងក្រោម៖",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )

    # ករណី Admin ចុច "អនុម័ត" វិក្កយបត្រ
    elif data.startswith("approve_"):
        if query.from_user.id != ADMIN_ID:
            return

        parts = data.split("_")
        buyer_id = int(parts[1])
        movie_id = parts[2]
        movie = MOVIES.get(movie_id)

        if movie:
            # ផ្ញើរឿងទៅឱ្យភ្ញៀវ
            await context.bot.send_message(
                chat_id=buyer_id,
                text=f"✅ **ការបង់ប្រាក់ត្រូវបានអនុម័ត!**\nអរគុណសម្រាប់ការគាំទ្ររឿង៖ **{movie['title']}**",
                parse_mode="Markdown",
            )
            if movie["type"] == "video":
                await context.bot.send_video(
                    chat_id=buyer_id,
                    video=movie["content"],
                    caption=movie["title"],
                    protect_content=True,  # ការពារមិនឱ្យភ្ញៀវ Forward ឬ Save វីដេអូបាន
                )
            else:
                await context.bot.send_message(
                    chat_id=buyer_id,
                    text=f"👉 ចុច Link ខាងក្រោមដើម្បីទស្សនា៖\n{movie['content']}",
                    protect_content=True,
                )

            await query.edit_message_caption(
                caption=query.message.caption + "\n\n✅ **ស្ថានភាព៖ បានអនុម័ត និងផ្ញើរឿងរួចរាល់!**",
                parse_mode="Markdown",
            )

    # ករណី Admin ចុច "បដិសេធ"
    elif data.startswith("reject_"):
        if query.from_user.id != ADMIN_ID:
            return

        buyer_id = int(data.split("_")[1])
        await context.bot.send_message(
            chat_id=buyer_id,
            text="❌ **ការបង់ប្រាក់ត្រូវបានបដិសេធ!** សូមពិនិត្យវិក្កយបត្ររបស់អ្នកម្តងទៀត ឬទាក់ទងមក Admin។",
            parse_mode="Markdown",
        )
        await query.edit_message_caption(
            caption=query.message.caption + "\n\n❌ **ស្ថានភាព៖ បានបដិសេធ!**",
            parse_mode="Markdown",
        )

# ៤. ពេលភ្ញៀវផ្ញើរូបភាពវិក្កយបត្រចូល Bot
async def handle_receipt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    movie_id = context.user_data.get("pending_movie")

    if not movie_id:
        await update.message.reply_text("សូមចុច /start ដើម្បីជ្រើសរើសរឿងជាមុនសិន មុននឹងផ្ញើវិក្កយបត្រ!")
        return

    movie = MOVIES[movie_id]
    photo_file_id = update.message.photo[-1].file_id

    await update.message.reply_text("⏳ វិក្កយបត្ររបស់អ្នកត្រូវបានបញ្ជូនទៅ Admin ហើយ។ សូមរង់ចាំបន្តិច...")

    # បញ្ជូនវិក្កយបត្រទៅឱ្យ Admin ពិនិត្យ
    admin_keyboard = [
        [
            InlineKeyboardButton("✅ អនុម័ត (ទម្លាក់រឿង)", callback_data=f"approve_{user.id}_{movie_id}"),
            InlineKeyboardButton("❌ បដិសេធ", callback_data=f"reject_{user.id}"),
        ]
    ]
    caption = (
        f"🔔 **មានការបញ្ជាទិញថ្មី!**\n"
        f"👤 ភ្ញៀវ៖ {user.full_name} (`{user.id}`)\n"
        f"🎬 រឿង៖ {movie['title']}\n"
        f"💵 តម្លៃ៖ {movie['price']}"
    )
    await context.bot.send_photo(
        chat_id=ADMIN_ID,
        photo=photo_file_id,
        caption=caption,
        reply_markup=InlineKeyboardMarkup(admin_keyboard),
        parse_mode="Markdown",
    )
    # សម្អាតការជ្រើសរើសបណ្តោះអាសន្ន
    context.user_data.pop("pending_movie", None)

# ៥. មុខងារជំនួយសម្រាប់ Admin ទាញយក File ID របស់វីដេអូ
async def get_video_file_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id == ADMIN_ID and update.message.video:
        file_id = update.message.video.file_id
        await update.message.reply_text(
            f"🎥 **នេះគឺជា File ID របស់វីដេអូនេះ៖**\n\n`{file_id}`\n\n(ចម្លងកូដនេះយកទៅដាក់ក្នុង MOVIES)",
            parse_mode="Markdown",
        )

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", get_my_id))
    app.add_handler(CallbackQueryHandler(handle_buttons))
    app.add_handler(MessageHandler(filters.PHOTO, handle_receipt))
    app.add_handler(MessageHandler(filters.VIDEO, get_video_file_id))

    print("✅ Bot កំពុងដំណើរការ...")
    app.run_polling()

if __name__ == "__main__":
    main()
