
import os
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHANNEL = "@ghostshopers"
SUPPORT = "@ghostsliderr"

purchases = {}


def main_menu():
    return ReplyKeyboardMarkup(
        [
            ["🛍️ Каталог"],
            ["📦 Мои покупки", "💬 Поддержка"]
        ],
        resize_keyboard=True
    )


def subscription_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "📢 Подписаться на канал",
            url="https://t.me/ghostshopers"
        )],
        [InlineKeyboardButton(
            "✅ Я подписался",
            callback_data="check"
        )]
    ])


async def is_subscribed(bot, user_id):
    try:
        member = await bot.get_chat_member(CHANNEL, user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception:
        return False


async def show_catalog(message):
    keyboard = [
        [InlineKeyboardButton(
            "Kinex — 10 gram | 360 грн / 9 TON",
            callback_data="kinex"
        )]
    ]

    await message.reply_text(
        "🛍️ Каталог Ghost Shop\n\nВыберите товар:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if await is_subscribed(context.bot, user_id):
        await update.message.reply_text(
            "👻 Добро пожаловать в Ghost Shop!",
            reply_markup=main_menu()
        )
        await show_catalog(update.message)
    else:
        await update.message.reply_text(
            "📢 Чтобы пользоваться ботом, подпишитесь на наш канал.\n\n"
            "После подписки нажмите кнопку ниже.",
            reply_markup=subscription_keyboard()
        )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id

    if query.data == "check":
        if await is_subscribed(context.bot, user_id):
            await query.answer("Подписка подтверждена!")
            await query.message.reply_text(
                "👻 Добро пожаловать в Ghost Shop!",
                reply_markup=main_menu()
            )
            await show_catalog(query.message)
        else:
            await query.answer(
                "Вы ещё не подписались на канал!",
                show_alert=True
            )

    elif query.data == "kinex":
        await query.answer()

        keyboard = [
            [InlineKeyboardButton(
                "💳 Оплатить 360 грн",
                callback_data="uah"
            )],
            [InlineKeyboardButton(
                "💎 Оплатить 9 TON",
                callback_data="ton"
            )]
        ]

        await query.message.reply_text(
            "🛍️ Kinex — 10 gram\n\n"
            "Цена: 360 грн или 9 TON\n\n"
            "Выберите способ оплаты:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data in ["uah", "ton"]:
        await query.answer()

        method = "360 грн" if query.data == "uah" else "9 TON"

        purchases.setdefault(user_id, []).append(
            "Kinex — 10 gram | " + method
        )

        await query.message.reply_text(
            "✅ Заявка создана!\n\n"
            "Товар: Kinex — 10 gram\n"
            "Оплата: " + method + "\n\n"
            "Для завершения заказа напишите в поддержку: "
            + SUPPORT,
            reply_markup=main_menu()
        )


async def messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user_id = update.effective_user.id

    if text == "🛍️ Каталог":
        await show_catalog(update.message)

    elif text == "📦 Мои покупки":
        items = purchases.get(user_id, [])

        if items:
            await update.message.reply_text(
                "📦 Ваши заявки:\n\n" + "\n".join(items),
                reply_markup=main_menu()
            )
        else:
            await update.message.reply_text(
                "У вас пока нет покупок.",
                reply_markup=main_menu()
            )

    elif text == "💬 Поддержка":
        await update.message.reply_text(
            "💬 Поддержка Ghost Shop:\n" + SUPPORT,
            reply_markup=main_menu()
        )


def main():
    if not TOKEN:
        raise RuntimeError("Не задан TELEGRAM_BOT_TOKEN!")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, messages)
    )

    app.run_polling()


if __name__ == "__main__":
    main()

