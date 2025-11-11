import os
import sys
from telethon.sync import TelegramClient
from telethon.errors import FloodWaitError
from telethon import types
import time
import asyncio


print('BACKUPER v0.1')

cha_list = ()
api_id = os.environ['API_ID']
api_hash = os.environ['API_HASH']

try:
    with TelegramClient('session_name', api_id, api_hash) as client:
        cha_list = client.get_dialogs()
except FloodWaitError as e:
    print(f"Wait {e.seconds} seconds before retrying.")
    time.sleep(e.seconds)
except Exception as e:
    print(f"Error: {e}")




BATCH_SIZE = 100
WAIT_TIME = 1
that_dir = os.path.dirname(os.path.abspath(sys.argv[0]))   


def first_level():
    while True:
        substring = input("'Exit' to exit. 'b' for backup. Enter substring to filter out channel: ").lower()
        if substring == 'exit':
            return
        if substring == 'b':
            with open("backup_list", "r") as file:
                channels = file.read().split('\n')
                for c in channels:
                    matches = list(filter(lambda k: c == k.name, cha_list))
                    if len(matches) < 1:
                        print(f'err: No channel found with name "{c}"')
                    
                    backup_folder = os.path.join(that_dir, matches[0].name)

                    if not os.path.isdir(backup_folder):
                        print(f'err: No channel folder found with name "{c}"')    
                    
                    all_entries = os.listdir(backup_folder)

                    numb = int(all_entries[-1].split('.')[0]) + 1
                    save_messages(matches[0], numb)
            return

        matches = list(filter(lambda k: substring in k.name.lower(), cha_list))
        if len(matches) < 10:
            if len(matches) == 0:
                print('err: No channels with that substring in name')
                continue

            if len(matches) == 1:
                second_level(matches[0])
                continue

            i = 0

            chosery = {}
            print(f"Choose:\n")
            for dialog in matches:
                if isinstance(dialog.entity, types.Channel):
                    chosery[i] = dialog
                    print(f"{i}. Channel: {dialog.name}")
                    i = i + 1
            while True:
                num = input("Number: ")
                try:
                    num = int(num)
                except Exception as e:
                    print('\nWrong number')
                    continue
                if num >= i:
                    print('\nWrong number')
                    continue
                second_level(chosery[num])
                break

def get_num(query):
    while True:
        num = input(query)
        try:
            num = int(num)
        except Exception as e:
            print('\nWrong number')
            continue
        break
    return num



def second_level(dialog):
    print(f"Working with channel: {dialog.name}")
    while True:
        print(f"""Choose:
0. Return level higher
1. Process every message.
2. Process every message with authors.
3. Backup from text.
""")
        num = get_num("Number: ")
        match num:
            case 0:
                return
            case 1:
                last_id = get_num("last_id: ")
                save_messages(dialog, last_id)
            case 2:
                last_id = get_num("last_id: ")
                save_messages(dialog, last_id, save_messages=True)
            case _:
                continue
        

def save_messages(dialog, last_id, save_messages=False):
    backup_folder = os.path.join(that_dir, dialog.name)
    os.makedirs(backup_folder, exist_ok=True)
   
    try:
        with TelegramClient('session_name', api_id, api_hash) as client:
            messages = client.get_messages(
                    dialog,
                    limit=100,
                    offset_id=last_id,
                    reverse=True
                )
    except FloodWaitError as e:
        print(f"Wait {e.seconds} seconds before retrying.")
        time.sleep(e.seconds)
    except Exception as e:
        print(f"Error: {e}")

    while len(messages) > 0:
        with TelegramClient('session_name', api_id, api_hash) as client:
            msg_id = 0
            for message in messages:
                # Skip service messages
                if not isinstance(message, types.Message):
                    continue

                msg_id = message.id
                msg_last_id = message.id
                

                if save_messages:
                    msg_id = str(msg_id) + "_" + str(message.sender.first_name)
                    if message.sender.username:
                        msg_id = msg_id + "_" + str(message.sender.username)

                
                if message.text:
                    with open(os.path.join(backup_folder, str(msg_id) + ".txt"), 'w', encoding='utf-8') as f:
                        f.write(message.text)
                        print(f"Saved text from message {message.id}")

                if message.photo:
                    photo_path = os.path.join(backup_folder, str(msg_id) + ".jpg")
                    client.download_media(message, file=photo_path)
                    print(f"Saved photo to {photo_path}")
            
                if message.video:
                    video_path = os.path.join(backup_folder, str(msg_id) + ".mp4")
                    client.download_media(message, file=video_path)
                    print(f"Saved video to {video_path}")

                if message.document and message.document.mime_type == 'image/webp':
                    stick_path = os.path.join(backup_folder, str(msg_id) + ".webp")
                    client.download_media(message, file=stick_path)
                    print(f"Saved sticker to {stick_path}")

                if message.document and message.document.mime_type == 'video/mp4':
                    for attr in message.document.attributes:
                        if hasattr(attr, 'round_message'):
                            media_type = 'video_message'
                            break
                    else:
                        gif_path = os.path.join(backup_folder, str(msg_id) + ".mp4")
                        client.download_media(message, file=gif_path)
                        print(f"Saved gif to {gif_path}")
              

                # Save audio if exists
                if message.audio:
                    audio_path = os.path.join(backup_folder, str(msg_id) + ".mp3")
                    client.download_media(message, file=audio_path)
                    print(f"Saved audio to {audio_path}")

                if message.voice:
                    voice_path = os.path.join(backup_folder, str(msg_id) + ".ogg")
                    client.download_media(message, file=voice_path)
                    print(f"Saved voice to {voice_path}")
                    
            time.sleep(2)
            last_id = msg_last_id
            messages = client.get_messages(
                    dialog,
                    limit=100,
                    offset_id=last_id,
                    reverse=True
                    )
        time.sleep(3)





if __name__ == '__main__':
    first_level()