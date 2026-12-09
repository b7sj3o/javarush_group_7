from telethon import events

from tg import client


async def send_message(user: str|int, message: str):
    await client.send_message(user, message)
    

async def get_history_count(user: str|int) -> int:
    entity = await client.get_entity(user)
    messages = await client.get_messages(entity, None)
    
    for message in messages:
        if message.text is None:
            print(message)
    
    return len(messages)


async def get_messages(
    chat: str|int,
    keywords: list[str],
    limit: int = 10
    ) -> tuple[list[dict[str, str]], int]:
    keywords = [keyword.lower() for keyword in keywords]
    
    entity = await client.get_entity(chat)
    result = []
    count = 0
    async for message in client.iter_messages(entity):
        count += 1
        text = message.text.lower()
        if any(keyword in text for keyword in keywords):
            result.append({
                "text": message.text,
                "date": message.date.strftime('%Y-%m-%d %H:%M')
            })
            
            if len(result) >= limit:
                break
            
    return result, count
    
        
        
@client.on(events.NewMessage(chats="vitalikkf", incoming=True))
async def new_message_handler(event):
    print(f"Отримано нове повідомлення від {event.sender_id}: {event.text}")
    if 'питання' in event.text.lower():
        await event.reply('Якщо у вас є питання, зверніться до нашого менеджера @manager_username')
