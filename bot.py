import json
import os
import random
import urllib.error
import urllib.request

BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
CHANNEL_ID = os.environ["CHANNEL_ID"].strip()

PROXY_SOURCES = [
    "https://raw.githubusercontent.com/SoliSpirit/mtproto/master/all_proxies.txt",
    "https://raw.githubusercontent.com/AliMohammad1384/MTProto-Proxy/main/proxies.txt",
]


def fetch_proxies():
    proxies = []
    seen = set()

    for url in PROXY_SOURCES:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                lines = resp.read().decode("utf-8", errors="ignore").splitlines()
                for line in lines:
                    link = line.strip()
                    if link.startswith(("https://t.me/proxy", "http://t.me/proxy", "tg://proxy")):
                        if link not in seen:
                            seen.add(link)
                            proxies.append(link)
        except Exception as e:
            print(f"Ошибка загрузки {url}: {e}")

    return proxies


def normalize_button_url(link: str):
    link = link.strip()
    if link.startswith("tg://proxy"):
        return "https://t.me/proxy" + link[len("tg://proxy"):]
    if link.startswith("http://"):
        return "https://" + link[len("http://"):]
    if link.startswith("https://t.me/"):
        return link
    return None


def send_post(proxy_list):
    if not proxy_list:
        print("Прокси не найдены.")
        return

    selected = random.sample(proxy_list, min(3, len(proxy_list)))

    buttons = []
    for i, raw_link in enumerate(selected, start=1):
        url = normalize_button_url(raw_link)
        if url:
            buttons.append([{"text": f"Connect Proxy #{i}", "url": url}])

    text = (
        "⚡ <b>TG Proxy Desk | Fresh MTProto</b>\n\n"
        "Click a button below to connect instantly:\n"
        "Нажми на кнопку ниже, чтобы подключиться:"
    )

    payload = {
        "chat_id": CHANNEL_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }

    if buttons:
        payload["reply_markup"] = {"inline_keyboard": buttons}

    api_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        api_url,
        data=data,
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            print("Ответ Telegram:", resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        print(f"Ошибка Telegram ({e.code}): {body}")
        raise


if __name__ == "__main__":
    all_proxies = fetch_proxies()
    send_post(all_proxies)