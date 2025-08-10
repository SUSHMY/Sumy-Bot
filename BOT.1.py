import asyncio
from datetime import datetime
import pytz
import re
import string
from telethon import TelegramClient, events

# ====== Налаштування =======
api_id = 29976470
api_hash = 'b7068f5c8aa923bfb6113e5d2bdc342f'
session_name = 'session_monitor'  # Файл сессии для сохранения авторизации
channels = [
    'sumygo',
    'UkraineAlarmSignal',
    'sumyregion',
    507775858,  # Твой Telegram ID для теста
]

keywords_per_channel = {
    'sumygo': {
        'red': ['суми в укриття','швидкісна ціль на суми','електро бпла над сумами',
                'на суми шахи','суми/район ракета','ракета суми-район',
                'суми швидкісна, може бути рсзв','суми укриття, ланцет косівщина/суми',
                'ланцет на суми через косівщину',],
        'yellow': ['сумська область - повітряна тривога!','сумський район - повітряна тривога!',
                   'загроза по та','загроза балістики','загроза балістики з курська','по шахедам відбій', 
                   'суми-район електричні бпла','загроза балістики з криму','без фіксації',
                   'ракета без фіксації більше','відбій загрози',],
        'green': ['зліт міг-31к',],
    },
    'UkraineAlarmSignal': {
        'red': ['⚠️ суми (сумська обл.)змі повідомляють про вибухи. будьте обережні!', 
                '🛸 суми (сумська обл.) загроза застосування бпла. перейдіть в укриття!',
                '🚀 суми (сумська обл.) загроза застосування високошвидкісних цілей. негайно прямуйте в укриття!',],
        'yellow': ['🚨 сумський район (сумська обл.) повітряна тривога. прямуйте в укриття!',
                   'повітряна тривога','💣 сумський район (сумська обл.) загроза застосування кабів. негайно прямуйте в укриття!',
                   '👁️ сумський район (сумська обл.) активність розвідувальних бпла. можлива робота ппо.',],
    },
    'sumyregion': {
        'red': ['на суми район⚠️', 'суми район в укриття, швидкісна⚠️','суми - уважно!',
                'суми в укриття⚠️','над містом, суми бути в укриттях⚠️','суми район в укриття ⚠️','суми-район-укриття ⚠️',
                'суми в укриття , невідомий бпла на місто⚠️⚠️⚠️','❗️суми укриття, ланцет косівщина/суми',
                'суми бути в укриття, ударні бпла на місто  ⚠️⚠️⚠️',],
        'yellow': ['сумська область по шахедам/герберам знову локаційно чисто станом на зараз. по т/а без загрози. ',
                   'суми-район, локаційно чисто. слідкую 🫡❤️','рн по та.','суми-район, локаційно чисто.', 'балістика з курська , в укриття⚠️⚠️⚠️',
                   'загроза балістики з маріуполя.', ' загроза балістики з криму.','локаційно зникли/впали😔',
                   'висока загроза балістики з курська всі в укриття⚠️','балістика з курська, в укриття⚠️⚠️',
                   'висока загроза балістики з воронежу всі в укриття⚠️','Впала 😔',],
        'green': ['рн по міг-31к. загроза пуску х-47м2 "кинджал".','зліт міг-31к. міг-31к - носій гіперзвукової ракети х-47м2 кинджал.',
                  'рн по міг-31 к/і загроза пуску х-47м2 "кинджал".',],
    },
    507775858: {  # тестовий канал
        'red': ['суми в укриття', 'швидкісна ціль на суми','електро бпла над сумами',
                '❗️❗️на суми шахи','❗️суми/район ракета','❗️ракета суми-район','суми швидкісна, може бути рсзв','❗️суми укриття, ланцет косівщина/суми',
                'ланцет на суми через косівщину','⚠️ суми (сумська обл.)змі повідомляють про вибухи. будьте обережні!', 
                '🛸 суми (сумська обл.) загроза застосування бпла. перейдіть в укриття!','на суми район⚠️', 'суми район в укриття, швидкісна⚠️','суми - уважно!',
                'суми в укриття⚠️','над містом, суми бути в укриттях⚠️','суми район в укриття ⚠️','суми-район-укриття ⚠️','суми в укриття , невідомий бпла на місто⚠️⚠️⚠️','❗️суми укриття, ланцет косівщина/суми',
                'суми бути в укриття, ударні бпла на місто  ⚠️⚠️⚠️','🚀 суми (сумська обл.) загроза застосування високошвидкісних цілей. негайно прямуйте в укриття!',],
        'yellow': ['🔴 сумська область - повітряна тривога!','🔴 сумський район - повітряна тривога!','загроза по та',
                   'загроза балістики','❗️загроза балістики з курська','по шахедам відбій', 
                   'суми-район електричні бпла','загроза балістики з криму','без фіксації','рн по та.',
                   'ракета без фіксації більше','відбій загрози','🚨 сумський район (сумська обл.) повітряна тривога. прямуйте в укриття!',
                   'повітряна тривога','💣 сумський район (сумська обл.) загроза застосування кабів. негайно прямуйте в укриття!',
                   '👁️ сумський район (сумська обл.) активність розвідувальних бпла. можлива робота ппо.','сумська область по шахедам/герберам знову локаційно чисто станом на зараз. по т/а без загрози. ',
                   'суми-район, локаційно чисто. слідкую 🫡❤️','суми-район, локаційно чисто.', 'балістика з курська , в укриття⚠️⚠️⚠️',
                   'загроза балістики з маріуполя.', ' загроза балістики з криму.','локаційно зникли/впали😔',
                   'висока загроза балістики з курська всі в укриття⚠️','балістика з курська, в укриття⚠️⚠️',
                   'висока загроза балістики з воронежу всі в укриття⚠️','Впала 😔',],
        'green': ['зліт міг-31к','рн по міг-31к. загроза пуску х-47м2 "кинджал".','зліт міг-31к. міг-31к - носій гіперзвукової ракети х-47м2 кинджал.',
                  'рн по міг-31 к/і загроза пуску х-47м2 "кинджал".',],
    }
}

alert_messages = {
    'green': "Sumy\n❗Alert❗\n🟩Threat level green🟩\nStay indoors",
    'yellow': "Sumy\n❗Alert❗\n🟨Threat level yellow🟨\nBe ready to go to the shelter. Use 2 wall rule / stay away from the windows",
    'red': "Sumy\n❗Alert❗\n🟥Threat level red🟥\nSeek the shelter / use 2 wall rule"
}

DRONE_REMINDER_TEXT = (
    "🛡️ Today, there is significant activity of reconnaissance drones in the Sumy.\n"
    "General recommendations for actions to take if you are near a drone:\n"
    "1. NPA employees who are in the fields and in the communities are advised to switch to airplane mode all mobile phones that are not used for work and communication.\n"
    "2. If you find yourself in an area where drones are detected, try to leave quickly. If that's not possible, seek shelter and move to a safe location.\n"
    "3. Avoid approaching objects that may be targets of surveillance operations. If you're near such places, try to leave the area as quickly as possible.\n"
    "4. Don't interfere with the drone's operations, don't take photos or videos of it.\n"
    "5. It's recommended to stay updated with the news and updates about the situation in the region published by the NPA security department and official sources.\n"
    "6. In case of such a situation, if it's safe, inform the NPA security department. This is necessary to provide necessary instructions and coordinate actions for all NPA employees.\n\n"
    "📍 Сьогодні в Сумах фіксується активність розвідувальних БПЛА.\n"
    "Загальні рекомендації щодо дій у разі, якщо поблизу вас знаходиться БПЛА:\n"
    "1. Працівникам NPA, які знаходяться у полях та в громадах, рекомендується перевести в режим політ усі мобільні телефони, які не задіяні для роботи та комунікації.\n"
    "2. Якщо ви знаходитеся на території де виявлено БПЛА, то намагайтеся швидко покинути її, якщо такої можливості немає - шукайте укриття та переміщуйтеся до безпечного місця.\n"
    "3. Уникайте наближення до об'єктів, які можуть бути ціллю розвідувальних операцій, якщо ви поблизу від таких місць, намагайтеся якомога швидше покинути ці ділянки.\n"
    "4. Не втручайтеся в роботу БПЛА, не фотографуйте і не знімайте його.\n"
    "5. Рекомендується слідкувати за новинами та оновленнями щодо ситуації в області які публікує відділ безпеки NPA та офіційні джерела.\n"
    "6. У разі виникнення такої ситуації, якщо це безпечно, проінформуйте відділ безпеки NPA. Це потрібно для надання необхідних вказівок та координації дій для всіх співробітників NPA."
)

client = TelegramClient(session_name, api_id, api_hash)
current_level = None
last_drone_reminder_date = None
target_group = -1002616002390  # ID вашої групи для сповіщень

def is_within_active_hours() -> bool:
    kyiv_tz = pytz.timezone("Europe/Kyiv")
    now = datetime.now(kyiv_tz)
    return 5 <= now.hour < 17

def normalize_text(s: str) -> str:
    s = s.lower()
    s = re.sub(f"[{re.escape(string.punctuation)}]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def phrase_in_text(phrases, text, require_sumy=False):
    sumy_variants = ['суми', 'сумська', 'сумщин']
    norm_text = normalize_text(text)
    for phrase in phrases:
        norm_phrase = normalize_text(phrase)
        if norm_phrase in norm_text:
            if require_sumy:
                if any(loc in norm_text for loc in sumy_variants):
                    return True
                else:
                    continue
            else:
                return True
    return False

def classify_threat(message_text, channel_id_or_username):
    # Визначаємо тип ключа: int чи str
    key = channel_id_or_username
    if isinstance(key, int):
        # Якщо у словнику ключі - рядки, можливо потрібно перевести у str
        if key not in keywords_per_channel:
            # Спроба перевірити як рядок
            key = str(key)
    if key not in keywords_per_channel:
        return None

    channel_keywords = keywords_per_channel[key]

    if phrase_in_text(channel_keywords['red'], message_text):
        return 'red'
    elif phrase_in_text(channel_keywords['yellow'], message_text):
        return 'yellow'
    elif phrase_in_text(channel_keywords['green'], message_text):
        return 'green'
    return None

@client.on(events.NewMessage(chats=channels))
async def handler(event):
    global current_level, last_drone_reminder_date
    try:
        message = event.message.message or ''
        # Визначаємо ключ для keywords_per_channel
        channel_id_or_username = event.chat_id or (event.chat.username if event.chat else None)

        print(f"📩 New message from {channel_id_or_username}: {message}")

        if not is_within_active_hours():
            print("⏰ Ignored (outside active hours).")
            return

        new_level = classify_threat(message, channel_id_or_username)
        now = datetime.now(pytz.timezone("Europe/Kyiv"))

        if new_level:
            if new_level != current_level:
                current_level = new_level
                print(f"🔔 Threat level changed to {new_level.upper()}. Sending alert.")
                await client.send_message(target_group, alert_messages[new_level])
            else:
                print(f"ℹ️ Threat level {new_level.upper()} received again — no duplicate alert.")
        else:
            print("ℹ️ No relevant threat keywords found.")

        # Пам’ятка по дронам
        drone_keywords = [
            '👁️ суми (сумська обл.) активність розвідувальних бпла. можлива робота ппо.',
            'м.суми - розвід бпла ворога.',
            'розвіддрон сумщина',
            'розвіддрон над сумами',
            'розвідувальний дрон суми',
            'в районі сум - ворожий розвідувальний бпла! можлива робота ппо.',
            'над м.суми - розвідувальний бпла противника',
            'в районі сум  -активність розвідувального бпла!',
            'розвідувальний бпла типу zala в районі сум',
        ]
        current_date = now.date()
        current_hour = now.hour

        if any(kw in message for kw in drone_keywords):
            if 5 <= current_hour < 17:
                if last_drone_reminder_date != current_date:
                    await client.send_message(target_group, DRONE_REMINDER_TEXT)
                    last_drone_reminder_date = current_date
                    print(f"📢 Full drone reminder sent at {now.isoformat()}")
                else:
                    short_drone_reminder = (
                        "🛡️ Today, there is significant activity of reconnaissance drones in the Sumy region.\n"
                        "📍 Сьогодні в Сумській області фіксується активність розвідувальних БПЛА.\n\n"
                        "🔁 General recommendations on what to do if a UAV is in your vicinity: are given above.\n"
                        "🔁 Загальні рекомендації щодо дій у разі, якщо поблизу вас знаходиться БПЛА: знаходяться вище."
                    )
                    await client.send_message(target_group, short_drone_reminder)
                    print(f"📢 Short drone alert sent at {now.isoformat()}")

    except Exception as e:
        print(f"❌ Error in handler: {e}")

async def main():
    print("🚨 Bot is starting...")
    await client.start()
    print("🚨 Bot is running and monitoring channels...")
    await client.run_until_disconnected()

if __name__ == '__main__':
    asyncio.run(main())