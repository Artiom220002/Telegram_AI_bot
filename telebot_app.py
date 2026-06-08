import time
import os
import subprocess
import base64
import ollama
import requests
import io
import telebot
from openai import OpenAI
ai_mode = 'online'
local_text_model='llama3'    #choose your local text model. You can install it running "ollama run 'model' (llama3)"
local_model_gemma = 'gemma4:e2b' #standart choosen local model
bot_username = ''                #bot username
current_local_model = local_model_gemma
url_openrouter = "https://openrouter.ai/api/v1"
local_model = 'gemma4:e2b'   #local model with image support. Same command for installing
url_titan = "https://api.titangpt.xyz/v1/" # Not necessary. Secondary online LLM provider base url
provider = 0 #standart provider (openrouter)
api = '' #openrouter api key (as standart provider)
base_urls = "https://openrouter.ai/api/v1" # Openrouter (primary api) base url
gpt_3 = 'openai/gpt-3.5' #Model name You can change value, but dont change name
gpt_4 = 'openai/gpt-4o' #Model name You can change value, but dont change name
gpt_120b = 'openai/gpt-oss-120b:free' #Model name You can change value, but dont change name
nvidia = 'nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free' #Model name You can change value, but dont change name
google = 'google/gemma-4-26b-a4b-it:free' #Model name You can change value, but dont change name
openrouter_free = 'openrouter/free' #Model name You can change value, but dont change name
gpt_4_titan = 'gpt-4o-2024-11-20' #Model name You can change value, but dont change name (This one is for secondary provider)
token_openai_openrouter = '' #token for openrouter
token_titan = '' #token for secondary provider (not necessary)
token_telegram = '' #telegram token
client = OpenAI(
  base_url=base_urls,
  api_key=api
)
model = gpt_120b
messages=[
    {"role": "system", "content": "You are helpful ai assistant"},
    ]
bot = telebot.TeleBot(token_telegram)
if model == gpt_4_titan:
    provider == 1
else:
    provider == 0
def parse_mode():
    global ai_mode
    if ai_mode == 'online':
        return 'online'
    if ai_mode == 'offline':
        return 'offline'
    if ai_mode == 'mixed':
        return mixed
@bot.message_handler(commands=['change_mode'])
def change_ai_mode(message):
    global ai_mode
    if ai_mode == 'online':
        subprocess.Popen('ollama serve', shell=True)
        ai_mode = 'offline'
        bot.reply_to(message,f'Current mode:{ai_mode}')
    elif ai_mode == 'offline':
        ai_mode = 'mixed'
        bot.reply_to(message,f'Current mode:{ai_mode}')
    elif ai_mode == 'mixed':
        os.system('pkill ollama')
        ai_mode = 'online'
        bot.reply_to(message,f'Current mode:{ai_mode}')
@bot.message_handler(commands=['change_provider'])
def change_provider(message):
    global provider
    global model
    global token_openai_openrouter
    global token_titan
    global gpt_4_titan
    global gpt_120b
    global api
    global base_urls
    global provider
    if provider == 1:
        base_urls = url_openrouter
        model = gpt_120b
        api = token_openai_openrouter
        provider = 0
        bot.reply_to(message, f"Provider: {provider}")
    elif provider == 0:
        base_urls = url_titan
        model = gpt_4_titan
        api = token_titan
        provider = 1
        bot.reply_to(message, f'Provider: {provider}')


@bot.message_handler(commands=["clear_context",'rm -rf /'])
def clear_context(message):
    bot.reply_to(message, "Context cleared")
    messages.clear()
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Howdy Partner?, print /help to get command list ")
@bot.message_handler(commands = ['help'])
def handle_help(message):
    bot.reply_to(message,"Hello! Here some bot commands:"
          " /help: Lists commands"
          " "
          "   /model: Get current model"
          ""
          "   /cmodel: change openai_openroutercurrent model (use /cmodel_help to see more)"
          ""
          "  /clear_context: clears context"
        '    /change_provider: changes LLM provider'
        "/change_mode: changes mode (online: use current LLM provider, mixed: Use local LLM for text and LLM provider for other staff. Offlne: Use local LLMs for everything)"
          )
@bot.message_handler(commands = ['cmodel_help'])
def cmodel_help(message):
    bot.reply_to(message, "/cmodel_1: change model to gpt-3.5, /cmodel_2: gpt-4o, /cmodel_3: gpt-120b, /cmodel_4: llama-3.2-3b, /cmodel_5: qwen")
@bot.message_handler(commands=['ban'])
def ban_user(message):
    if message.reply_to_message:
        chat_id = message.chat.id
        user_to_ban = message.reply_to_message.from_user.id
        try:
            bot.ban_chat_member(chat_id, user_to_ban)
            bot.reply_to(message, "Banned!")
        except Exception as e:
            bot.reply_to(message, f"Can not ban")
@bot.message_handler(commands=['mute'])
def mute_user(message):
    if message.reply_to_message:
        chat_id = message.chat.id
        user_id = message.reply_to_message.from_user.id
        mute_until = int(time.time()) + 3600

        try:
            bot.restrict_chat_member(
                chat_id, 
                user_id, 
                until_date=mute_until,
                can_send_messages=False,
                can_send_media_messages=False,
                can_send_polls=False,
                can_send_other_messages=False
            )
            bot.reply_to(message, f"Muted for 1 hour")
        except Exception as e:
            bot.reply_to(message, f"Cannnot mute")
    else:
        bot.reply_to(message, "Please reply on user's question")
@bot.message_handler(commands=['unmute'])
def unmute_user(message):
    if message.reply_to_message:
        chat_id = message.chat.id
        user_id = message.reply_to_message.from_user.id
        try:
            bot.restrict_chat_member(
                chat_id, 
                user_id,
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_polls=True,
                can_send_other_messages=True
            )
            bot.reply_to(message, f"Unmuted!")
        except Exception as e:
            bot.reply_to(message, f"Cannot unmute")
    else:
        bot.reply_to(message, "Please reply on user's question")
@bot.message_handler(commands=['model'])
def get_current_model(message):
    bot.reply_to(message, f"Current model: {model}, Current local model {current_local_model}")
@bot.message_handler(commands=['cmodel_1'])
def change_model_gpt_3(message):
    global model
    model = gpt_3
    bot.reply_to(message, f"Current model: {model}, Currnet local model: {current_local_model}")
@bot.message_handler(commands=['cmodel_2'])
def change_model_gpt_4(message):
    global model
    model = gpt_4
    bot.reply_to(message, f"Current model: {model}, Current local model: {current_local_model}")
@bot.message_handler(commands=['cmodel_3'])
def change_model_120b(message):
    global model
    model = gpt_120b
    bot.reply_to(message, f"Current model: {model}, Current local model: {current_local_model}")
@bot.message_handler(commands=['cmodel_4'])
def change_model_nvidia(message):
    global model
    model = nvidia
    bot.reply_to(message, f"Current model: {model}, Current local model: {current_local_model}")
@bot.message_handler(commands=['cmodel_5'])
def change_model_google(message):
    global model
    model = google
    bot.reply_to(message, f"Current model: {model}, Current local model: {current_local_model}")
@bot.message_handler(commands=['cmodel_6'])
def change_model_openrouter(message):
    global model
    model = openrouter_free
    bot.reply_to(message, f"Current model: {model}, Current local model: {current_local_model}")
@bot.message_handler(commands=['clmodel1'])
def change_local_model_llama(message):
    global model
    global current_local_model
    global local_text_model
    current_local_model = local_text_model
    bot.reply_to(message, f"Current model: {model}, Current local model: {current_local_model}")
@bot.message_handler(commands=['clmodel2'])
def change_local_model_gemma(message):
    global model
    global current_local_model
    current_local_model = local_model
    bot.reply_to(message, f'Current model: {model}, Current local model: {current_local_model}')
@bot.message_handler(commands=["clear_context",'rm -rf /'])
def clear_context(message):
    bot.reply_to(message, "Context cleared")
def ask_ai(prompt):
    messages.append({"role": "user", "content": prompt})
def ask_ai_mixed(prompt):
    global messages
    messages.append({"role": "user", "content": prompt})
    response = ollama.chat(
    model=current_local_model,
    messages=messages
        )
    return response['message']['content']
def ask_ai_offline_photo_no_caption(photo):
    global local_model
    global messages
    current_local_model = local_model_gemma
    messages.append({
            "role": "user",
            "content": "Describe this image in detail.",
            "images": [photo],  
        })
    response = ollama.chat(model=current_local_model,
    messages=messages)
    return response['message']['content']
def ask_ai_offline_photo(photo, prompt):
    global local_model
    global messages
    messages.append({
        'role': 'user',
        'content': prompt,
        'images': [photo]
    })
    current_local_model = local_model_gemma
    response = ollama.chat(
    model=current_local_model,
    messages=messages
    )
    return response['message']['content']
def ask_ai_photo(photo,prompt):
    messages.append({"role": "user","content":[ {"type":"text","text": prompt}, {"type": "image_url", "image_url": {"url": photo }}]})
def ask_ai_photo_no_caption(photo):
    messages.append({"role": "user", "content":[{"type":"text","text": "Do anything with this photo you want. You can describe it or react on it"}, {"type": "image_url", "image_url": {"url": photo }}]})
def ask_ai_photo_b64(photo,prompt):
    messages.append({"role": "user","content":[ {"type":"text","text": prompt}, {"type": "input_image", "input_image": {"data": photo, 'format': 'jpg' }}]})
def ask_ai_photo_b64_no_caption(photo):
    messages.append({"role": "user","content":[ {"type":"text","text": "You received an photo. you can do anything you want with it. For example react or describe"}, {"type": "input_image", "input_image": {"data": photo, 'format': 'jpg' }}]})
def ask_ai_audio(audio):
    messages.append({"role": "user","content":[ {"type":"text","text": "Describe this song and return its name"}, {"type": "input_audio", "input_audio": {"data": audio, 'format': 'mp3' }}]})
def ask_ai_voice(voice):
    messages.append({"role": "user","content":[ {"type":"text","text": "Answer question asked in audio. If no question asked, describe it"}, {"type": "input_audio", "input_audio": {'data': voice,'format': 'oga' }}]})
@bot.message_handler(content_types=['text'])
def message_handle(message):
    if message.chat.type in ["group", "supergroup"]:
        print(message.text)
        if f"{bot_username}" in message.text:
            new_message = message.text
            new_text = new_message.replace(bot_username, '').strip()
            if ai_mode == 'online':
                ask_ai(new_text)
                response = client.chat.completions.create(
                model=model,
                messages=messages
                )
                bot.reply_to(message, response.choices[0].message.content)
            if ai_mode == 'mixed':
                bot.reply_to(message, ask_ai_mixed(new_text))

            if ai_mode == 'offline':
                bot.reply_to(message, ask_ai_mixed(new_text))

        if "/ai" in message.text:
            new_message = message.text
            new_text = new_message.replace('/ai', '').strip()
            if ai_mode == 'online':
                ask_ai(new_text)
                response = client.chat.completions.create(
                model=model,
                messages=messages
                )
                bot.reply_to(message, response.choices[0].message.content)
            if ai_mode == 'mixed':
                bot.reply_to(message, ask_ai_mixed(new_text))

            if ai_mode == 'offline':
                bot.reply_to(message, ask_ai_mixed(new_text))

    else:
        if ai_mode == 'online':
                ask_ai(message.text)
                response = client.chat.completions.create(
                model=model,
                messages=messages
                )
                bot.reply_to(message, response.choices[0].message.content)
        if ai_mode == 'mixed':
            bot.reply_to(message, ask_ai_mixed(message.text))

        if ai_mode == 'offline':
            bot.reply_to(message, ask_ai_mixed(message.text))
        print(message.text)
@bot.message_handler(content_types=['new chat members'])
def welcome(message):
    bot.reply_to(message, f"Иди нахуй :),{message.new_chat_members[0].first_name}! Тебя не звали")
@bot.message_handler(content_types=['photo'])
def handle_photos(message):
    global ai_mode
    if provider == 0:
        if message.chat.type in ['group','supergroup']:
            if '/ai' in  message.caption:
                file_id = message.photo[-1].file_id
                new_message = message.caption
                new_message.replace('/ai','').strip()
                print(new_message)
                prompt = new_message.replace(bot_username, '').strip()
                file_info = bot.get_file(file_id)
                file_url = f"https://api.telegram.org/file/bot{token_telegram}/{file_info.file_path}"
                print(file_url)
                if ai_mode == 'offline':
                    photo_bytes = requests.get(file_url)
                    photo_content = photo_bytes.content
                    bot.reply_to(message, ask_ai_offline_photo(photo_content,prompt))
                else:
                    ask_ai_photo(file_url,prompt)
                    response = client.chat.completions.create(
                    model=model,
                    messages=messages
                     )
                    bot.reply_to(message, response.choices[0].message.content)
        else:
            file_id = message.photo[-1].file_id
            new_message = message.caption
            if new_message == None:
                file_info = bot.get_file(file_id)
                file_url = f"https://api.telegram.org/file/bot{token_telegram}/{file_info.file_path}"
                print(file_url)
                if ai_mode == 'offline':
                    photo_bytes = requests.get(file_url)
                    photo_content = photo_bytes.content
                    bot.reply_to(message, ask_ai_offline_photo_no_caption(photo_content))
                else:
                    ask_ai_photo_no_caption(file_url)
                    response = client.chat.completions.create(
                    model=model,
                    messages=messages
                )
                    bot.reply_to(message, response.choices[0].message.content)
            else:   
                file_id = message.photo[-1].file_id
                new_message = message.caption
                new_message.replace('/ai','').strip()
                print(new_message)
                prompt = new_message.replace(bot_username, '').strip()
                file_info = bot.get_file(file_id)
                file_url = f"https://api.telegram.org/file/bot{token_telegram}/{file_info.file_path}"
                print(file_url)
                if ai_mode == 'offline':
                    photo_bytes = requests.get(file_url)
                    photo_content = photo_bytes.content
                    bot.reply_to(ask_ai_offline_photo(photo_data,prompt))
                else:
                    ask_ai_photo(file_url,prompt)
                    response = client.chat.completions.create(
                    model=model,
                    messages=messages
                    )
                    bot.reply_to(message, response.choices[0].message.content)
    else:
        handle_photos_titan(message)
def handle_photos_titan(message):
    global ai_mode
    if provider == 1:
        if message.chat.type in ['group','supergroup']:
            if '/ai' in message.caption:
                file_id = message.photo[-1].file_id
                new_message = message.caption
                print(new_message)
                prompt = new_message.replace(bot_username, '').strip()
                file_info = bot.get_file(file_id)
                print(file_info.file_path)
                file_url = f"https://api.telegram.org/file/bot{token_telegram}/{file_info.file_path}"
                photo_bytes = requests.get(file_url)
                photo_file = io.BytesIO(photo_bytes.content)
                photo_file.name = "photo.jpg"
                photo_data = base64.b64encode(photo_file.read()).decode('utf-8')
                print(photo_data)
                if ai_mode == 'offline':
                    photo_content = photo_bytes.content
                    bot.reply_to(message, ask_ai_offline_photo(photo_content, prompt))
                else:
                    ask_ai_photo_b64(photo_data,prompt)
                    response = client.chat.completions.create(
                    model=model,
                    messages=messages
                    )
                    bot.reply_to(message, response.choices[0].message.content)


        else:
            if message.caption == None:
                file_id = message.photo[-1].file_id
                new_message = message.caption
                print(new_message)
                file_info = bot.get_file(file_id)
                print(file_info.file_path)
                file_url = f"https://api.telegram.org/file/bot{token_telegram}/{file_info.file_path}"
                photo_bytes = requests.get(file_url)
                photo_file = io.BytesIO(photo_bytes.content)
                photo_file.name = "photo.jpg"
                photo_data = base64.b64encode(photo_file.read()).decode('utf-8')
                print(photo_data)
                if ai_mode == 'offline':
                    bot.reply_to(message, ask_ai_offline_photo_no_caption(photo_bytes.content))
                else:
                    ask_ai_photo_b64_no_caption(photo_data)
                    response = client.chat.completions.create(
                    model=model,
                    messages=messages
                    )
                    bot.reply_to(message, response.choices[0].message.content)

            else:
                file_id = message.photo[-1].file_id
                new_message = message.caption
                print(new_message)
                prompt = new_message.replace(bot_username, '').strip()
                file_info = bot.get_file(file_id)
                print(file_info.file_path)
                file_url = f"https://api.telegram.org/file/bot{token_telegram}/{file_info.file_path}"
                photo_bytes = requests.get(file_url)
                photo_file = io.BytesIO(photo_bytes.content)
                photo_file.name = "photo.jpg"
                photo_data = base64.b64encode(photo_file.read()).decode('utf-8')
                print(photo_data)
                if ai_mode == 'offline':
                    bot.reply_to(message, ask_ai_offline_photo(photo_bytes.content, prompt))
                ask_ai_photo_b64(photo_data,prompt)
                response = client.chat.completions.create(
                model=model,
                messages=messages
                )
                bot.reply_to(message, response.choices[0].message.content)




@bot.message_handler(content_types=['voice'])
def handle_voice(message):
    file_info = bot.get_file(message.voice.file_id)
    print(file_info.file_path)
    file_url = f"https://api.telegram.org/file/bot{token_telegram}/{file_info.file_path}"
    voice_bytes = requests.get(file_url)
    voice_file = io.BytesIO(voice_bytes.content)
    voice_file.name = "audio.oga"
    voice_data = base64.b64encode(voice_file.read()).decode('utf-8')
    print(voice_data)
    ask_ai_voice(voice_data)
    response = client.chat.completions.create(
  model=model,
  messages=messages
    )
    bot.reply_to(message, response.choices[0].message.content)
@bot.message_handler(content_types=['audio'])
def handle_audio(message):
    file_info = bot.get_file(message.audio.file_id)
    file_url = f"https://api.telegram.org/file/bot{token_telegram}/{file_info.file_path}"
    audio_bytes = requests.get(file_url)
    audio_file = io.BytesIO(audio_bytes.content)
    audio_file.name = "audio.mp3"
    print(file_url)
    audio_data = base64.b64encode(audio_file.read()).decode('utf-8')
    print(audio_data)
    ask_ai_audio(audio_data)
    response = client.chat.completions.create(
  model=model,
  messages=messages
    )
    bot.reply_to(message, response.choices[0].message.content)

bot.infinity_polling()

