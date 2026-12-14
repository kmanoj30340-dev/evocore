import os
import sys
import json
import time
import sqlite3
import urllib.request
import urllib.parse
import memory
import brain
import learner
import swarm

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
OWNER_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

def init_tg_db():
    conn = sqlite3.connect(memory.DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS tg_state (k TEXT PRIMARY KEY, v TEXT)")
    conn.commit()
    conn.close()

def get_offset():
    conn = sqlite3.connect(memory.DB_PATH)
    row = conn.execute("SELECT v FROM tg_state WHERE k='offset'").fetchone()
    conn.close()
    return int(row[0]) if row else 0

def set_offset(val):
    conn = sqlite3.connect(memory.DB_PATH)
    conn.execute("INSERT OR REPLACE INTO tg_state (k, v) VALUES ('offset', ?)", (str(val),))
    conn.commit()
    conn.close()

def send_message(text, chat_id=None):
    cid = str(chat_id or OWNER_ID).strip()
    if not BOT_TOKEN or not cid:
        return False
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = json.dumps({"chat_id": cid, "text": text[:4000]}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status == 200
    except Exception as e:
        print(f"[TG ERROR] {e}")
        return False

def send_alert(issue, fix_needed):
    msg = f"⚠️ EvoCore Human Help Needed\n\nIssue: {issue}\nSuggested Fix: {fix_needed}"
    send_message(msg)

def handle_text(text):
    low = text.lower().strip()
    if low in ("/start", "status", "/status"):
        skills = [f"{s[0]} (v{s[1]})" for s in memory.list_skills()]
        return f"Radhe Radhe! EvoCore 120B online hai.\nActive Skills ({len(skills)}): {', '.join(skills) or 'None'}"
    if any(k in low for k in ["internet se", "research ", "search "]):
        res = learner.auto_research(text, limit=2)
        return brain.ask_brain(f"Summarize what you just researched for: {text}")
    if any(k in low for k in ["skill banao", "tool banao", "build a "]):
        ok, name = swarm.run_swarm(text)
        return f"Skill '{name}' {'evolve & deployed!' if ok else 'failed after 3 tries.'}"
    return brain.ask_brain(text)

def check_and_reply():
    if not BOT_TOKEN or not OWNER_ID:
        return
    init_tg_db()
    offset = get_offset()
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates?offset={offset}&timeout=1"
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"[TG POLL ERROR] {e}")
        return

    for upd in data.get("result", []):
        set_offset(upd["update_id"] + 1)
        msg = upd.get("message", {})
        chat_id = str(msg.get("chat", {}).get("id", ""))
        text = msg.get("text", "").strip()
        if not text or chat_id != str(OWNER_ID):
            continue
        print(f"[TG IN] {text}")
        reply = handle_text(text)
        send_message(reply, chat_id)
        print(f"[TG OUT] Sent reply.")

if __name__ == "__main__":
    memory.init_db()
    if "--live" in sys.argv:
        print("=== EvoCore Telegram Live Mode (Ctrl+C to stop) ===")
        while True:
            check_and_reply()
            time.sleep(3)
    else:
        check_and_reply()
