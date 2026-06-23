import logging
from decouple import config
from asgiref.sync import sync_to_async
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from bot.bot_engine import process_message

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = `logging`.getLogger(__name__)

# Wrap Django ORM calls for async context
async_process = sync_to_async(process_message, thread_sensitive=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    response = await async_process(chat_id, 'hello', platform='telegram')
    await update.message.reply_text(response, parse_mode='Markdown')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    response = await async_process(chat_id, 'menu', platform='telegram')
    await update.message.reply_text(response, parse_mode='Markdown')


async def scores(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    response = await async_process(chat_id, 'scores', platform='telegram')
    await update.message.reply_text(response, parse_mode='Markdown')


async def matches(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    response = await async_process(chat_id, 'matches', platform='telegram')
    await update.message.reply_text(response, parse_mode='Markdown')


async def tickets(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    response = await async_process(chat_id, 'tickets', platform='telegram')
    await update.message.reply_text(response, parse_mode='Markdown')


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    text = update.message.text
    response = await async_process(chat_id, text, platform='telegram')
    await update.message.reply_text(response, parse_mode='Markdown')


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f'Update {update} caused error {context.error}')


def run_telegram_bot():
    token = config('TELEGRAM_BOT_TOKEN')
    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler('start',   start))
    app.add_handler(CommandHandler('help',    help_command))
    app.add_handler(CommandHandler('scores',  scores))
    app.add_handler(CommandHandler('matches', matches))
    app.add_handler(CommandHandler('tickets', tickets))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_error_handler(error_handler)

    logger.info('Kenya Sport Bot is running on Telegram...')
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    run_telegram_bot()
