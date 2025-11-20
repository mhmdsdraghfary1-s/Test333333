# واردات کتابخانه‌ها
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup  # برای آپدیت‌ها، دکمه‌ها
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters  # برای هندلرها
import asyncio  # برای اجرای async

# تنظیمات (این‌ها رو جایگزین کن)
TOKEN = 8575765118:AAENx_jC8If_6mjcLOG8NQqHcWCD_QVKFoA
CHANNEL_ID = @tttttttt44446i  # آیدی عددی کانال (یا "@username")
ADMIN_ID = 7434881500   # آیدی عددی ادمین (خودت)

# هندلر دستور /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # پیام خوش‌آمدگویی به کاربر
    await update.message.reply_text(
        "سلام! 📥\nهر پیامی (متن، عکس، ویدیو، فایل و...) که می‌خوای تو کانال منتشر بشه برام بفرست.\nمن برات می‌فرستم برای ادمین تأیید کنه 😉"
    )

# هندلر دریافت پیام‌های کاربر (هر نوع پیامی جز دستورات)
async def receive_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user  # اطلاعات کاربر
    message = update.message  # پیام کاربر

    # ساخت دکمه‌های inline برای ادمین
    keyboard = [
        [
            InlineKeyboardButton("✅ تأیید و انتشار", callback_data=f"approve_{message.message_id}_{user.id}"),  # دیتا برای شناسایی
            InlineKeyboardButton("❌ رد کردن", callback_data=f"reject_{message.message_id}_{user.id}"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)  # markup دکمه‌ها

    # فوروارد پیام کاربر به ادمین
    forwarded = await message.forward(chat_id=ADMIN_ID)  # فوروارد کن و ذخیره کن

    # ارسال اطلاعات کاربر به ادمین با دکمه‌ها
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=f"پیام جدید از کاربر:\nنام: {user.full_name}\nآیدی: {user.id}\nیوزرنیم: @{user.username or 'ندارد'}",
        reply_markup=reply_markup
    )

    # پاسخ به کاربر
    await message.reply_text("پیامت با موفقیت ارسال شد ✅\nبعد از بررسی ادمین در کانال منتشر می‌شه.")

# هندلر کلیک روی دکمه‌ها
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query  # کوئری دکمه
    await query.answer()  # تأیید کلیک

    data = query.data  # دیتای دکمه
    user_id = query.from_user.id  # چک کن ادمین باشه

    if user_id != ADMIN_ID:
        await query.edit_message_text("شما ادمین نیستید! 🚫")
        return

    if data.startswith("approve_"):
        # استخراج آیدی پیام و کاربر
        _, msg_id, sender_id = data.split("_")
        # فوروارد پیام اصلی به کانال (از چت ادمین)
        await context.bot.forward_message(
            chat_id=CHANNEL_ID,
            from_chat_id=ADMIN_ID,
            message_id=int(msg_id)
        )
        # ویرایش پیام ادمین
        await query.edit_message_text("پیام با موفقیت در کانال منتشر شد ✅")
        # نوتیفیکیشن به کاربر
        await context.bot.send_message(int(sender_id), "پیامت در کانال منتشر شد 🎉")

    elif data.startswith("reject_"):
        # استخراج
        _, msg_id, sender_id = data.split("_")
        # ویرایش پیام ادمین
        await query.edit_message_text("پیام رد شد ❌")
        # نوتیفیکیشن به کاربر (می‌تونی دلیل اضافه کنی)
        await context.bot.send_message(int(sender_id), "متأسفانه پیامت تأیید نشد 😔\nدلیل: محتوای نامناسب (یا هر دلیل دیگه)")

# تابع اصلی برای اجرای بات
async def main():
    # ساخت اپلیکیشن با توکن
    app = Application.builder().token(TOKEN).build()

    # اضافه کردن هندلرها
    app.add_handler(CommandHandler("start", start))  # برای /start
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, receive_message))  # برای همه پیام‌ها جز دستورات
    app.add_handler(CallbackQueryHandler(button_handler))  # برای دکمه‌ها

    print("بات در حال اجراست...")  # لاگ
    await app.run_polling()  # شروع polling

# اجرای کد
if __name__ == '__main__':
    asyncio.run(main())