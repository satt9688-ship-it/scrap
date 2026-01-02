from telethon import TelegramClient, events
from telethon.tl.functions.messages import ImportChatInviteRequest, CheckChatInviteRequest
from telethon.errors import UserAlreadyParticipantError
import re
import os
import base64

api_id = '31000002'                
api_hash = '71009a72a3839af80021f1b4010c27e2'
phone_number = '+959682764695'

client = TelegramClient('myscraper_session', api_id, api_hash)

def decode_base64(text):
    try:
        missing_padding = len(text) % 4
        if missing_padding:
            text += '=' * (4 - missing_padding)
        return base64.b64decode(text).decode('utf-8', errors='ignore')
    except:
        return None

def extract_cards(text):
    cards = []
    
    regex = r'\d{15,16}[\|\:\/\-\s]\d{2}[\|\:\/\-\s]\d{2,4}[\|\:\/\-\s]\d{3,4}'


    found_direct = re.findall(regex, text)
    cards.extend(found_direct)

    if "/decrypt" in text:
        try:
            parts = text.split("/decrypt")
            if len(parts) > 1:
                base64_str = parts[1].strip().split()[0]
                decoded = decode_base64(base64_str)
                if decoded:
                    found_in_b64 = re.findall(regex, decoded)
                    cards.extend(found_in_b64)
        except:
            pass

    
    words = text.split()
    for word in words:
        if len(word) > 20 and "|" not in word and "http" not in word:
            decoded = decode_base64(word)
            if decoded:
                found_in_word = re.findall(regex, decoded)
                cards.extend(found_in_word)

    
    cleaned_cards = set()
    for card in cards:
        clean_card = re.sub(r'[ \:\/\-]', '|', card)
        cleaned_cards.add(clean_card)

    return list(cleaned_cards)

@client.on(events.NewMessage(pattern=r'/scr'))
async def handler(event):
    sender = await event.get_sender()
    me = await client.get_me()
    if sender.id != me.id:
        return

    msg_parts = event.message.text.split()
    if len(msg_parts) < 3:
        await event.reply("⚠️ Usage:\n`/scr https://t.me/+AbCdEfG 1000`\n`/scr @channel 5000`")
        return

    input_str = msg_parts[1]
    
    # 🔥 LINK HANDLING LOGIC 🔥
    target = None
    
    status_msg = await event.reply(f"🔄 Connecting to target...")

    try:
        
        if "t.me/+" in input_str or "joinchat" in input_str:
            try:
                hash_val = input_str.split("+")[-1].strip().split("/")[0]
                try:
                    updates = await client(ImportChatInviteRequest(hash_val))
                    target = updates.chats[0]
                except UserAlreadyParticipantError:
                    invite = await client(CheckChatInviteRequest(hash_val))
                    target = invite.chat
            except Exception as e:
                await status_msg.edit(f"❌ Invalid Link: {e}")
                return

        
        elif input_str.lstrip("-").isdigit():
            target = int(input_str)

        else:
            target = input_str
        try:
            limit_amount = int(msg_parts[2])
        except:
            await status_msg.edit("⚠️ Amount must be a number!")
            return

        chat_title = target.title if hasattr(target, 'title') else str(target)
        await status_msg.edit(f"⏳ Scraping {limit_amount} msgs from `{chat_title}`...\n(Collecting to virus.txt)")
        
        cards_list = set()

        
        async for message in client.iter_messages(target, limit=limit_amount):
            if message.text:
                found_ccs = extract_cards(message.text)
                for cc in found_ccs:
                    cards_list.add(cc)
        if len(cards_list) > 0:
            file_name = "virus.txt"  
            
            with open(file_name, "w") as f:
                for cc in cards_list:
                    f.write(cc + "\n")
            
            caption = (
                f"✅ **Scraping Done!**\n"
                f"📁 File: `{file_name}`\n"
                f"🔍 Found: {len(cards_list)} Unique Cards\n"
                f"🤖 Bot by: @Rusisvirus"
            )
            await client.send_file(event.chat_id, file_name, caption=caption)
            os.remove(file_name)
            await status_msg.delete()
        else:
            await status_msg.edit(f"❌ No CCs found in last {limit_amount} messages.")

    except Exception as e:
        await status_msg.edit(f"⚠️ Error: {str(e)}")

print("✅ Bot Updated! Saved as virus.txt & Improved Detection.")
client.start(phone=phone_number)
client.run_until_disconnected()