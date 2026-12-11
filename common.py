HELP = 'Use /antispam on or /antispam off as a group admin. Off by default; admins are exempt. Link filtering may remove legitimate links. Grant delete rights and disable privacy mode in BotFather so the bot can see messages.'
import os
from telegram import Update
from telegram.ext import Application, CommandHandler

async def start(update, context):
    name = update.effective_user.first_name if update.effective_user else 'friend'
    lang = context.user_data.get('language', 'uz')
    greeting = {'uz': f'Salom, {name}!', 'ru': f'Привет, {name}!', 'en': f'Hello, {name}!'}[lang]
    await update.effective_message.reply_text(greeting + ' 👋\n' + HELP + '\n/language uz|ru|en')

async def choose_language(update, context):
    code = context.args[0].lower() if len(context.args) == 1 else ''
    if code not in ('uz', 'ru', 'en'):
        await update.effective_message.reply_text('Til / Язык / Language: /language uz | ru | en')
        return
    context.user_data['language'] = code
    await update.effective_message.reply_text({'uz': 'Til tanlandi.', 'ru': 'Язык выбран.', 'en': 'Language selected.'}[code])

def run(handlers):
    token = os.environ.get('TELEGRAM_BOT_TOKEN')
    if not token:
        raise SystemExit('Set TELEGRAM_BOT_TOKEN first')
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('help', start))
    app.add_handler(CommandHandler('language', choose_language))
    for handler in handlers:
        app.add_handler(handler)
    app.run_polling(allowed_updates=Update.ALL_TYPES)
