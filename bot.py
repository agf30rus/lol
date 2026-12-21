import os
import random
import urllib.request
import json

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]

PROXY_SOURCES = [
    "https://raw.githubusercontent.com/SoliSpirit/mtproto/master/all_proxies.txt",
    "https://raw.githubusercontent.com/ALIILAPRO/MTProtoProxy/main/mtproto.txt",
]

def fetch_proxies():
    proxies = []
    for url in PROXY_SOURCES:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                lines = resp.read().decode("utf-8", errors="ignore").splitlines()
                for line in lines:
                    line = line.strip()
                    if line.startswith("https://t.me/proxy?"):
                        proxies.append(line)
        except Exception as e:
            print(f"Ошибка загрузки {url}: {e}")
    return list(set(proxies))

def send_post(proxy_list):
    if not proxy_list:
        print("Прокси не найдены.")
        return

    selected = random.sample(proxy_list, min(3, len(proxy_list)))

    text = (
        "⚡ <b>TG Proxy Desk | Fresh MTProto</b>\n\n"
        "Click a button below to connect instantly:\n"
        "Нажми на кнопку ниже, чтобы подключиться:"
    )

    buttons = []
    for i, link in enumerate(selected, start=1):
        buttons.append([{"text": f"🔌 Connect Proxy #{i}", "url": link}])

    payload = {
        "chat_id": CHANNEL_ID,
        "text": text,
        "parse_mode": "HTML",
        "reply_markup": {"inline_keyboard": buttons},
        "disable_web_page_preview": True,
    }

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        print("Ответ Telegram:", resp.read().decode("utf-8"))

if __name__ == "__main__":
    all_proxies = fetch_proxies()
    send_post(all_proxies)
