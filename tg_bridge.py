import os, json, sqlite3, urllib.request, urllib.parse, urllib.error

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
OWNER_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
DB_PATH = "evocore.db"

def _init_tg_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS tg_state (key TEXT PRIMARY KEY, val TEXT)")
    conn.commit()
    conn.close()

def _get_state(key, default="0"):
    _init_tg_db()
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT val FROM tg_state WHERE key=?", (key,)).fetchone()
    conn.close()
    return row[0] if row else default

def _set_state(key, val):
    _init_tg_db()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT OR REPLACE INTO tg_state (key, val) VALUES (?, ?)", (key, str(val)))
    conn.commit()
    conn.close()

def _tg_api(method, params=None):
    url = f"https://api.telegram.org/bot{TOKEN}/{method}"
    data = urllib.parse.urlencode(params or {}).encode("utf-8")
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))

def send_msg(text):
    if not TOKEN or not OWNER_ID:
        print(f"[TG] Skip send: TOKEN={'OK' if TOKEN else 'MISSING'}, CHAT_ID={'OK' if OWNER_ID else 'MISSING'}")
        return False
    try:
        _tg_api("sendMessage", {"chat_id": OWNER_ID, "text": text[:4000]})
        print("[TG] Message sent to owner!")
        return True
    except Exception as e:
        print(f"[TG SEND ERROR] {e}")
        return False

def alert_blocker(title, details):
    msg = f"🚨 EVOCORE BLOCKER\n\nIssue: {title}\nDetails: {details[:1500]}\n\nReply here to guide me."
    return send_msg(msg)

send_blocker_alert = alert_blocker

def _build_status():
    skills = [f[:-3] for f in sorted(os.listdir("skills")) if f.endswith(".py") and not f.startswith("_")] if os.path.isdir("skills") else []
    recent = ""
    try:
        conn = sqlite3.connect(DB_PATH)
        rows = conn.execute("SELECT goal, outcome, created_at FROM evolution_log ORDER BY id DESC LIMIT 3").fetchall()
        conn.close()
        recent = "\n".join([f"- [{r[2][:16]}] {r[1][:90]}" for r in rows])
    except Exception:
        recent = "No logs yet."
    return f"EvoCore Online (24/7 Cloud)\nTotal Skills: {len(skills)}\nSkills: {', '.join(skills[-8:])}\n\nRecent Evolution:\n{recent}"

def check_and_reply():
    print(f"[TG] Sync start | TOKEN={'OK' if TOKEN else 'MISSING'} | CHAT_ID={'OK' if OWNER_ID else 'MISSING'}")
    if not TOKEN or not OWNER_ID:
        print("[TG] ERROR: GitHub Secrets me TELEGRAM_BOT_TOKEN ya TELEGRAM_CHAT_ID missing hai!")
        return

    offset = int(_get_state("last_update_id", "0"))
    try:
        res = _tg_api("getUpdates", {"offset": offset + 1, "timeout": 1})
    except urllib.error.HTTPError as e:
        if e.code == 409:
            print("[TG] Webhook conflict (409) mila, auto-clearing webhook...")
            _tg_api("deleteWebhook", {"drop_pending_updates": "false"})
            res = _tg_api("getUpdates", {"offset": offset + 1, "timeout": 1})
        else:
            print(f"[TG POLL HTTP ERROR] {e.code} {e.reason}")
            return
    except Exception as e:
        print(f"[TG POLL ERROR] {e}")
        return

    updates = res.get("result", [])
    print(f"[TG] Found {len(updates)} new message(s) (offset={offset})")
    if not updates:
        return

    max_id = offset
    for u in updates:
        uid = u.get("update_id", 0)
        if uid > max_id:
            max_id = uid
        msg = u.get("message") or {}
        chat_id = str(msg.get("chat", {}).get("id", "")).strip()
        text = (msg.get("text") or "").strip()
        if not text:
            continue
        if chat_id != OWNER_ID:
            print(f"[TG] Ignored chat_id={chat_id} (expected OWNER_ID={OWNER_ID})")
            continue

        print(f"[TG IN] Owner: {text}")
        low = text.lower()
        if low in ("status", "/status", "ping", "/start"):
            send_msg(_build_status())
        elif low in ("skills", "/skills"):
            skills = [f[:-3] for f in sorted(os.listdir("skills")) if f.endswith(".py") and not f.startswith("_")] if os.path.isdir("skills") else []
            send_msg("Evolved Skills:\n" + "\n".join(f"- {s}" for s in skills))
        else:
            try:
                import brain
                reply = brain.ask_brain(
                    "You are EvoCore, an autonomous self-evolving AI. Reply concisely in Roman Hinglish.",
                    text,
                    max_tokens=600
                )
                send_msg(reply or "EvoCore active hai, command samajh aa gaya.")
            except Exception as e:
                send_msg(f"EvoCore active hai, lekin brain reply error: {e}")

    _set_state("last_update_id", max_id)
