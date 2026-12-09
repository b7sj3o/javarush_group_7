import asyncio
from telethon import TelegramClient
from decouple import config

API_ID = config('TG_API_ID', cast=int)
API_HASH = config('TG_API_HASH')
SESSION_NAME = config('SESSION_NAME')

# Створюємо клієнт
client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

async def main():
    # Підключаємось до Telegram
    await client.start()
    # Отримуємо інформацію про себе
    # me = await client.get_me()
    # print(f"Ви увійшли як: {me.first_name} {me.last_name}")
    
    # entity = await client.get_entity("durov")
    # print(f"Назва: {entity.title}, ID: {entity.id}")
    
    # async for message in client.iter_messages("vitalikkf", limit=10):
    #     sender = await message.get_sender()
    #     print(f"[{message.date.strftime('%Y-%m-%d %H:%M')}] {sender.username}: {message.text}")  
    
    # await client.send_message("vitalikkf", "Привіт! Тест!")
    await client.send_file("vitalikkf", "./main.py", caption="Код")
    
    # Відключаємось
    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())