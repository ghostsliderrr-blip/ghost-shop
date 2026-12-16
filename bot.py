
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHANNEL = "@ghostshopers"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📢 Подписаться на канал", url="https://t.me/ghostshopers")],
        [InlineKeyboardButton("✅ Я подписался", callback_data="check")]
    ]
    await update.message.reply_text(
        "📢 Чтобы пользоваться ботом, подпишитесь на наш канал.\n\n"
        "После подписки нажмите «✅ Я подписался».",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    member = await context.bot.get_chat_member(CHANNEL, query.from_user.id)

    if member.status in ["member", "administrator", "creator"]:
        await query.message.reply_text("👻 Добро пожаловать в Ghost Shop!")
    else:
        await query.answer("Вы ещё не подписались на канал!", show_alert=True)

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(check, pattern="^check$"))
    app.run_polling()

if __name__ == "__main__":
    main()
