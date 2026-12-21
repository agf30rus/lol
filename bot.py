import html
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


def normalize_url(link: str):
    link = link.strip()
    if link.startswith("tg://proxy"):
        url = "https://t.me/proxy" + link[len("tg://proxy"):]
    elif link.startswith("http://"):
        url = "https://" + link[len("http://"):]
    elif link.startswith("https://t.me/"):
        url = link
    else:
        return None

    if any(ch.isspace() for ch in url) or len(url) > 256:
        return None
    return url


def post_telegram(payload: dict):
    api_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        api_url,
        data=data,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def send_post(proxy_list):
    if not proxy_list:
        print("Прокси не найдены.")
        return

    random.shuffle(proxy_list)
    normalized = []
    for raw_link in proxy_list:
        u = normalize_url(raw_link)
        if u and u not in normalized:
            normalized.append(u)
        if len(normalized) == 3:
            break

    buttons = [
        [{"text": f"Connect Proxy #{i}", "url": u}]
        for i, u in enumerate(normalized, start=1)
    ]

    links_block = "\n".join(
        f"{i}. <code>{html.escape(u)}</code>" for i, u in enumerate(normalized, start=1)
    )

    text = (
        "⚡ <b>TG Proxy Desk | Fresh MTProto</b>\n\n"
        "Click a button below to connect instantly:\n"
        "Нажми на кнопку ниже, чтобы подключиться:\n\n"
        f"{links_block}"
    )

    payload = {
        "chat_id": CHANNEL_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if buttons:
        payload["reply_markup"] = {"inline_keyboard": buttons}

    try:
        res = post_telegram(payload)
        print("Ответ Telegram:", res)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        print(f"Ошибка Telegram ({e.code}) с кнопками: {body}")

        # Запасной вариант: отправляем пост без кнопок
        payload.pop("reply_markup", None)
        try:
            res = post_telegram(payload)
            print("Отправлено без кнопок:", res)
        except urllib.error.HTTPError as e2:
            body2 = e2.read().decode("utf-8", errors="ignore")
            print(f"Ошибка Telegram ({e2.code}) без кнопок: {body2}")
            raise


if __name__ == "__main__":
    all_proxies = fetch_proxies()
    send_post(all_proxies)