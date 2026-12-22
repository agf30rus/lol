import html
import json
import os
import random
import time
import urllib.parse
import urllib.request

BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
CHANNEL_ID = os.environ.get("CHANNEL_ID", "").strip()
WEBAPP_URL = os.environ.get("WEBAPP_URL", "https://agf30rus.github.io/lol/").strip()
PROXY_SOURCE = "https://raw.githubusercontent.com/SoliSpirit/mtproto/master/all_proxies.txt"

API_BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"
_CACHE = {"ts": 0.0, "items": []}


def api_call(method: str, payload: dict):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{API_BASE}/{method}",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8", errors="ignore"))


def get_proxies():
    now = time.time()
    if _CACHE["items"] and now - _CACHE["ts"] < 180:
        return _CACHE["items"]
    try:
        req = urllib.request.Request(PROXY_SOURCE, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            lines = resp.read().decode("utf-8", errors="ignore").splitlines()
        seen, items = set(), []
        for raw in lines:
            u = raw.strip()
            if u.startswith("tg://proxy"):
                u = "https://t.me/proxy" + u[len("tg://proxy"):]
            if u.startswith("https://t.me/proxy") and u not in seen:
                seen.add(u)
                items.append(u)
        if items:
            _CACHE["items"] = items
            _CACHE["ts"] = now
    except Exception as e:
        print("Proxy fetch error:", e)
    return _CACHE["items"]


def main_keyboard():
    rows = [
        [{"text": "⚡ Открыть Mini App", "web_app": {"url": WEBAPP_URL}}],
        [
            {"text": "🎲 3 прокси", "callback_data": "proxies"},
            {"text": "🛡️ Мой слот", "callback_data": "slot"},
        ],
    ]
    if CHANNEL_ID.startswith("@"):
        rows.append([{"text": "📢 Канал", "url": f"https://t.me/{CHANNEL_ID.lstrip('@')}"}])
    return {"inline_keyboard": rows}


def send_msg(chat_id, text, keyboard=None):
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if keyboard:
        payload["reply_markup"] = keyboard
    api_call("sendMessage", payload)


def format_proxies_text():
    pool = get_proxies()
    if not pool:
        return "Не удалось загрузить список прокси. Попробуй позже."
    picked = random.sample(pool, min(3, len(pool)))
    blocks = []
    for i, url in enumerate(picked, start=1):
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        server = (qs.get("server") or ["—"])[0]
        port = (qs.get("port") or ["—"])[0]
        secret = (qs.get("secret") or ["—"])[0]
        blocks.append(
            f"<b>#{i}</b> · <a href=\"{html.escape(url)}\">Connect</a>\n"
            f"Server: <code>{html.escape(server)}</code>\n"
            f"Port: <code>{html.escape(port)}</code>\n"
            f"Secret: <code>{html.escape(secret)}</code>"
        )
    return "⚡ <b>TG Proxy Desk</b> · <i>MTProto</i>\n\n" + "\n\n".join(blocks)


def run_polling():
    offset = 0
    print("ProxyDesk bot started...")
    while True:
        try:
            res = api_call("getUpdates", {"offset": offset, "timeout": 25})
            for upd in res.get("result", []):
                offset = upd["update_id"] + 1
                if "message" in upd:
                    msg = upd["message"]
                    chat_id = msg["chat"]["id"]
                    text = (msg.get("text") or "").strip()
                    if text.startswith("/start"):
                        send_msg(
                            chat_id,
                            "⚡ <b>TG Proxy Desk</b>\n\n"
                            "Открывай Mini App для подключения в один клик, бери свежие MTProto-прокси "
                            "или проверь статус слота.",
                            main_keyboard(),
                        )
                    elif "t.me/proxy" in text or text.startswith("tg://proxy"):
                        norm = "https://t.me/proxy" + text[len("tg://proxy"):] if text.startswith("tg://proxy") else text
                        qs = urllib.parse.parse_qs(urllib.parse.urlparse(norm).query)
                        server = (qs.get("server") or ["—"])[0]
                        port = (qs.get("port") or ["—"])[0]
                        secret = (qs.get("secret") or ["—"])[0]
                        send_msg(
                            chat_id,
                            f"🔎 <b>Разбор ссылки</b>\n"
                            f"Server: <code>{html.escape(server)}</code>\n"
                            f"Port: <code>{html.escape(port)}</code>\n"
                            f"Secret: <code>{html.escape(secret)}</code>",
                            {"inline_keyboard": [[{"text": "⚡ Подключить", "url": norm}]]},
                        )
                    else:
                        send_msg(chat_id, "Выбери действие в меню:", main_keyboard())
                elif "callback_query" in upd:
                    cq = upd["callback_query"]
                    chat_id = cq["message"]["chat"]["id"]
                    data = cq.get("data", "")
                    api_call("answerCallbackQuery", {"callback_query_id": cq["id"]})
                    if data == "proxies":
                        send_msg(chat_id, format_proxies_text(), main_keyboard())
                    elif data == "slot":
                        send_msg(
                            chat_id,
                            "🛡️ <b>Мой слот</b>\nСтатус: <code>Нет активной подписки</code>\n"
                            "Выделенные прокси и аренда появятся здесь после подключения сервера.",
                            main_keyboard(),
                        )
        except Exception as e:
            print("Polling error:", e)
            time.sleep(3)


if __name__ == "__main__":
    run_polling()