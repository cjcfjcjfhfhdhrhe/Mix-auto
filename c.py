import asyncio
import logging
import aiosqlite
from telethon import TelegramClient, events
from telethon.tl.types import ReplyKeyboardMarkup, KeyboardButtonRow, KeyboardButton

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

API_ID = 2040
API_HASH = "b18441a1ff607e10a989891a5462e627"
BOT_TOKEN = "8985271005:AAELoWXeTJPJvrmQNH-hUUTD1mlehLaudXY"
ADMIN_ID = 7673430882

DB_FILE = "cisauto.db"

async def init_db():
    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                balance INTEGER DEFAULT 0
            )
        """)
        await db.commit()

def get_main_menu(is_admin=False):
    rows = [
        KeyboardButtonRow([KeyboardButton(text="👤 Профили"), KeyboardButton(text="⚡ Рассылка")]),
        KeyboardButtonRow([KeyboardButton(text="💬 Сообщения"), KeyboardButton(text="👥 Группы")]),
        KeyboardButtonRow([KeyboardButton(text="🤖 Создать своего бота"), KeyboardButton(text="⚙️ Настройки")]),
        KeyboardButtonRow([KeyboardButton(text="💎 Подписка"), KeyboardButton(text="❓ Поддержка")]),
    ]
    if is_admin:
        rows.append(KeyboardButtonRow([KeyboardButton(text="🛠 Админ-панель")]))
    return ReplyKeyboardMarkup(rows=rows, resize=True)

def setup_handlers(client):

    @client.on(events.NewMessage(incoming=True, pattern='/start'))
    async def start_handler(event):
        user_id = event.sender_id
        username = event.sender.username or "NoUsername"
        
        async with aiosqlite.connect(DB_FILE) as db:
            await db.execute(
                "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)", 
                (user_id, username)
            )
            await db.commit()

        is_admin = (user_id == ADMIN_ID)
        await event.respond(
            "🤖 **Добро пожаловать в CisAuto!**\n"
            "Профессиональная система автоматизации и управления ботами.",
            buttons=get_main_menu(is_admin)
        )

    @client.on(events.NewMessage(incoming=True, pattern='👤 Профили'))
    async def profiles_handler(event):
        await event.respond("👤 **Управление профилями**\nЗдесь вы можете настраивать аккаунты и сессии для работы.", buttons=get_main_menu(event.sender_id == ADMIN_ID))

    @client.on(events.NewMessage(incoming=True, pattern='⚡ Рассылка'))
    async def broadcast_handler(event):
        await event.respond("⚡ **Модуль рассылки**\nВыберите тип рассылки или настройте новую кампанию.", buttons=get_main_menu(event.sender_id == ADMIN_ID))

    @client.on(events.NewMessage(incoming=True, pattern='💬 Сообщения'))
    async def messages_handler(event):
        await event.respond("💬 **Управление текстом рассылки**\nНастройте шаблоны сообщений для отправки.", buttons=get_main_menu(event.sender_id == ADMIN_ID))

    @client.on(events.NewMessage(incoming=True, pattern='👥 Группы'))
    async def groups_handler(event):
        await event.respond("👥 **Управление группами**\nСписок активных чатов и целевых групп.", buttons=get_main_menu(event.sender_id == ADMIN_ID))

    @client.on(events.NewMessage(incoming=True, pattern='🤖 Создать своего бота'))
    async def create_bot_handler(event):
        await event.respond(
            "⚠️ **Создание своего бота**\n\n"
            "Бесплатно создать собственного бота нельзя. Эта услуга предоставляется только на платной основе и стоит **25 звёзд** (Telegram Stars).\n\n"
            "Для заказа напишите администратору: **@cisq2**",
            buttons=get_main_menu(event.sender_id == ADMIN_ID)
        )

    @client.on(events.NewMessage(incoming=True, pattern='⚙️ Настройки'))
    async def settings_handler(event):
        await event.respond("⚙️ **Системные настройки**\nКонфигурация параметров работы бота.", buttons=get_main_menu(event.sender_id == ADMIN_ID))

    @client.on(events.NewMessage(incoming=True, pattern='💎 Подписка'))
    async def subscription_handler(event):
        await event.respond("💎 **Меню подписки PREMIUM**\nПолучите доступ ко всем расширенным функциям без ограничений.", buttons=get_main_menu(event.sender_id == ADMIN_ID))

    @client.on(events.NewMessage(incoming=True, pattern='❓ Поддержка'))
    async def support_handler(event):
        await event.respond("❓ По всем вопросам обращайтесь к администратору: **@cisq2**", buttons=get_main_menu(event.sender_id == ADMIN_ID))

    @client.on(events.NewMessage(incoming=True, pattern='🛠 Админ-панель'))
    async def admin_panel_handler(event):
        if event.sender_id == ADMIN_ID:
            async with aiosqlite.connect(DB_FILE) as db:
                async with db.execute("SELECT COUNT(*) FROM users") as cursor:
                    row = await cursor.fetchone()
                    total_users = row[0] if row else 0

            await event.respond(
                f"🛠 **Панель администратора CisAuto**\n\n"
                f"• Статус: Активен\n"
                f"• Всего пользователей в базе: `{total_users}`",
                buttons=get_main_menu(is_admin=True)
            )
        else:
            await event.respond("⛔ У вас нет прав администратора.")

async def main():
    await init_db()
    client = TelegramClient("cisauto_full_session", API_ID, API_HASH)
    await client.start(bot_token=BOT_TOKEN)
    setup_handlers(client)
    logging.info("Полнофункциональный бот CisAuto успешно запущен!")
    await client.run_until_disconnected()

if __name__ == '__main__':
    asyncio.run(main())
