
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHANNEL = "@ghostshopers"

purchases = {}

def main_menu():
    return ReplyKeyboardMarkup(
        [["🛍️ Каталог"], ["📦 Мои покупки", "💬 Поддержка"]],
        resize_keyboard=True
    async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    member = await context.bot.get_chat_member(CHANNEL, user_id)

    if member.status in ["member", "administrator", "creator"]:
        await update.message.reply_text(
            "👻 Добро пожаловать в Ghost Shop!",
            reply_markup=main_menu()
        )
        await show_catalog(update, context)
    else:
        keyboard = [
            [InlineKeyboardButton("📢 Подписаться на канал", url="https://t.me/ghostshopers")],
            [InlineKeyboardButton("✅ Я подписался", callback_data="check")]
        ]
        await update.message.reply_text(
            "📢 Подпишитесь на канал, чтобы пользоваться ботом.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )



async def show_catalog(update, context):
    keyboard = [[InlineKeyboardButton("Kinex — 10 gram | 360 грн / 9 TON", callback_data="kinex")]]
    await update.message.reply_text("🛍️ Каталог товаров:", reply_markup=InlineKeyboardMarkup(keyboard))

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if query.data == "check":
        member = await context.bot.get_chat_member(CHANNEL, user_id)
        if member.status in ["member", "administrator", "creator"]:
            await query.message.reply_text("✅ Подписка подтверждена!", reply_markup=main_menu())
        else:
            await query.answer("Вы ещё не подписались!", show_alert=True)

    elif query.data == "kinex":
        keyboard = [
            [InlineKeyboardButton("💳 Оплатить 360 грн", callback_data="uah")],
            [InlineKeyboardButton("💎 Оплатить 9 TON", callback_data="ton")],
            [InlineKeyboardButton("⬅️ Назад", callback_data="back")]
        ]
        await query.message.reply_text(
            "🛍️ Kinex — 10 gram\n\nЦена: 360 грн или 9 TON\n\nВыберите способ оплаты:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data in ["uah", "ton"]:
        method = "360 грн" if query.data == "uah" else "9 TON"
        purchases.setdefault(user_id, []).append("Kinex — 10 gram | " + method)
        await query.message.reply_text(
            "✅ Заявка создана!\n\nТовар: Kinex — 10 gram\nОплата: " + method +
            "\n\nНапишите в поддержку, чтобы получить реквизиты и завершить заказ.",
            reply_markup=main_menu()
        )

    elif query.data == "back":
        await query.message.reply_text("🛍️ Каталог:", reply_markup=main_menu())

async def messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user_id = update.effective_user.id

    if text == "🛍️ Каталог":
        await show_catalog(update, context)
    elif text == "📦 Мои покупки":
        items = purchases.get(user_id, [])
        if items:
            await update.message.reply_text("📦 Ваши заявки:\n\n" + "\n".join(items), reply_markup=main_menu())
        else:
            await update.message.reply_text("У вас пока нет покупок.", reply_markup=main_menu())
    elif text == "💬 Поддержка":
        await update.message.reply_text("💬 По вопросам заказа напишите: @ghostsliderr", reply_markup=main_menu())

def main():
    if not TOKEN:
        raise RuntimeError("Не задан TELEGRAM_BOT_TOKEN в переменных хостинга.")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, messages))
    app.run_polling()

if __name__ == "__main__":
    main()
    
