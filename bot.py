import json
import os
import urllib.error
import urllib.request

BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
CHANNEL_ID = os.environ["CHANNEL_ID"].strip()

payload = {
    "chat_id": CHANNEL_ID,
    "text": "test",
}

url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
req = urllib.request.Request(
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)

try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        print("OK:", resp.read().decode("utf-8"))
except urllib.error.HTTPError as e:
    body = e.read().decode("utf-8", errors="ignore")
    print("TG ERR:", e.code, body)
    raise