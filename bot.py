import html
import json
import os
import random
import urllib.error
import urllib.parse
import urllib.request

BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
CHANNEL_ID = os.environ["CHANNEL_ID"].strip()

# Только живой источник, чтобы не ловить 404 в логах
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

