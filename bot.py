import html
import json
import os
import random
import urllib.error
import urllib.parse
import urllib.request

BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
CHANNEL_ID = os.environ["CHANNEL_ID"].strip()
BOT_URL = os.environ.get("BOT_URL", "").strip()
CHANNEL_URL = os.environ.get("CHANNEL_URL", "").strip()

DEFAULT_BOT_URL = "https://t.me/desk_vpn_bot"
PROXY_SOURCES = [
    "https://raw.githubusercontent.com/SoliSpirit/mtproto/master/all_proxies.txt",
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


def parse_proxy_parts(url: str):
    parsed = urllib.parse.urlparse(url)
    qs = urllib.parse.parse_qs(parsed.query)
    server = (qs.get("server") or ["—"])[0]
    port = (qs.get("port") or ["—"])[0]
    secret = (qs.get("secret") or ["—"])[0]
    return server, port, secret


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
    items = []
    for raw_link in proxy_list:
        u = normalize_url(raw_link)
        if u and all(existing_u != u for existing_u, _ in items):
            items.append((u, parse_proxy_parts(u)))
        if len(items) == 3:
            break

    if CHANNEL_URL.startswith(("https://", "http://")):
        share_target = CHANNEL_URL
    elif CHANNEL_ID.startswith("@"):
        share_target = f"https://t.me/{CHANNEL_ID.lstrip('@')}"
    else:
        share_target = DEFAULT_BOT_URL

    share_url = f"https://t.me/share/url?url={urllib.parse.quote(share_target)}"
    bot_url = BOT_URL if BOT_URL.startswith(("https://", "http://")) else DEFAULT_BOT_URL

    inline_keyboard = []
    if len(items) >= 2:
        inline_keyboard.append([
            {"text": "Connect #1", "url": items[0][0]},
            {"text": "Connect #2", "url": items[1][0]},
        ])
    elif len(items) == 1:
        inline_keyboard.append([{"text": "Connect #1", "url": items[0][0]}])

    second_row = []
    if len(items) >= 3:
        second_row.append({"text": "Connect #3", "url": items[2][0]})
    second_row.append({"text": "📤 Share", "url": share_url})
    inline_keyboard.append(second_row)

    bottom_row = []
    if CHANNEL_URL.startswith(("https://", "http://")):
        bottom_row.append({"text": "📢 Канал", "url": CHANNEL_URL})
    bottom_row.append({"text": "🤖 Открыть бота", "url": bot_url})
    inline_keyboard.append(bottom_row)

    reply_markup = {"inline_keyboard": inline_keyboard}

    blocks = []
    for i, (_, (server, port, secret)) in enumerate(items, start=1):
        blocks.append(
            f"<b>#{i}</b>\n"
            f"Server: <code>{html.escape(server)}</code>\n"
            f"Port: <code>{html.escape(port)}</code>\n"
            f"Secret: <code>{html.escape(secret)}</code>"
        )

    text = (
        "⚡ <b>TG Proxy Desk</b> · <i>MTProto</i>\n\n"
        + "\n\n".join(blocks)
    )

    payload = {
        "chat_id": CHANNEL_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
        "reply_markup": reply_markup,
    }

    try:
        res = post_telegram(payload)
        print("Ответ Telegram:", res)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        print(f"Ошибка Telegram ({e.code}) с кнопками: {body}")
        payload.pop("reply_markup", None)
        res = post_telegram(payload)
        print("Отправлено без кнопок:", res)


if __name__ == "__main__":
    all_proxies = fetch_proxies()
    send_post(all_proxies)