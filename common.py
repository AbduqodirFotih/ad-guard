HELP = 'Use /antispam on or /antispam off as a group admin. Off by default; admins are exempt. Link filtering may remove legitimate links. Grant delete rights and disable privacy mode in BotFather so the bot can see messages.'
import os
from telegram import Update
from telegram.ext import Application, CommandHandler

async def start(update, context):
    name = update.effective_user.first_name if update.effective_user else 'friend'
    await update.effective_message.reply_text(f"Hello, {name}! 👋\n" + HELP)

def run(handlers):
    token = os.environ.get('TELEGRAM_BOT_TOKEN')
    if not token:
        raise SystemExit('Set TELEGRAM_BOT_TOKEN first')
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('help', start))
    for handler in handlers:
        app.add_handler(handler)
    app.run_polling(allowed_updates=Update.ALL_TYPES)
