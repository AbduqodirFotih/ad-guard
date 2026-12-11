from contextlib import closing
import logging
import re
import sqlite3
import os
from telegram.constants import ChatMemberStatus
from telegram.error import TelegramError
from telegram.ext import CommandHandler, MessageHandler, filters
from common import run

PATTERN = re.compile(r"(?:https?://|www\.|t\.me/|telegram\.me/|@[A-Za-z][A-Za-z0-9_]{4,}|\b[A-Za-z0-9-]+\.(?:com|net|org|uz|ru|io)\b)", re.I)
DB = os.getenv('BOT_DB', 'settings.sqlite3')

def enabled(chat_id):
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS settings (chat_id INTEGER PRIMARY KEY, enabled INTEGER NOT NULL)')
        row=db.execute('SELECT enabled FROM settings WHERE chat_id=?', (chat_id,)).fetchone()
        return bool(row and row[0])

def set_enabled(chat_id, state):
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS settings (chat_id INTEGER PRIMARY KEY, enabled INTEGER NOT NULL)')
        db.execute('INSERT INTO settings VALUES (?,?) ON CONFLICT(chat_id) DO UPDATE SET enabled=excluded.enabled', (chat_id,int(state)))

def contains_link(text, entities=()):
    return bool(PATTERN.search(text or '')) or any(x.type in ('url','text_link','mention') for x in entities)

async def admin(update, context):
    if not update.effective_user or update.effective_chat.type not in ('group','supergroup'):
        return False
    try:
        member=await context.bot.get_chat_member(update.effective_chat.id, update.effective_user.id)
        return member.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)
    except TelegramError:
        return False

async def toggle(update, context):
    if not await admin(update, context):
        await update.effective_message.reply_text('Only group admins can change moderation settings.')
        return
    if len(context.args)!=1 or context.args[0] not in ('on','off'):
        await update.effective_message.reply_text('Use /antispam on or /antispam off')
        return
    set_enabled(update.effective_chat.id, context.args[0]=='on')
    await update.effective_message.reply_text('Link moderation: ' + context.args[0])

async def moderate(update, context):
    msg=update.effective_message
    if not msg or not update.effective_user or not enabled(update.effective_chat.id): return
    if not contains_link((msg.text or '')+' '+(msg.caption or ''), list(msg.entities or ())+list(msg.caption_entities or ())): return
    try:
        member=await context.bot.get_chat_member(update.effective_chat.id, update.effective_user.id)
        if member.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER): return
        await msg.delete()
    except TelegramError:
        logging.warning('Could not verify user or delete message', exc_info=True)

if __name__ == '__main__':
    run([CommandHandler('antispam', toggle), MessageHandler(filters.ChatType.GROUPS & ~filters.COMMAND, moderate)])
