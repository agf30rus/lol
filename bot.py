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

    share_url = (
        f"https://t.me/share/url?url={urllib.parse.quote('https://t.me/' + CHANNEL_ID.lstrip('@'))}"
        if CHANNEL_ID.startswith("@")
        else "https://t.me/share/url?url=https%3A%2F%2Ft.me%2F"
    )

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

    reply_markup = {"inline_keyboard": inline_keyboard} if inline_keyboard else None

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
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup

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