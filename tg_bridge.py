import os, json, urllib.request, urllib.parse

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
OWNER_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

def send_msg(text):
    if not TOKEN or not OWNER_ID:
        return False
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        data = urllib.parse.urlencode({"chat_id": OWNER_ID, "text": text[:4000]}).encode("utf-8")
        urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=15).read()
        print("[TG] Alert sent to owner!")
        return True
    except Exception as e:
        print(f"[TG SEND ERROR] {e}")
        return False

def alert_blocker(title, details):
    return send_msg(f"EVOCORE BLOCKER\n\nIssue: {title}\nDetails: {details[:1500]}")

send_blocker_alert = alert_blocker

def check_and_reply():
    print("[TG] Instant Chat active on Cloudflare Worker (GitHub handles 24/7 evolution + blocker alerts).")
