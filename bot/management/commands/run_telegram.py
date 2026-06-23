from django.core.management.base import BaseCommand
from bot.telegram_bot import run_telegram_bot


class Command(BaseCommand):
    help = 'Run the Telegram bot'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('Starting Kenya Sport Bot on Telegram...')
        )
        run_telegram_bot()

