import os, sys, re, json, time, math, random, sqlite3
import urllib.request, urllib.parse
from datetime import datetime, timezone

DB_PATH = "organism_brain.db"
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
OWNER_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

SEEDS = [
    "consciousness", "evolution", "intelligence", "universe", "python",
    "memory", "curiosity", "physics", "energy", "time", "algorithm", "mind"
]
GOOD_WORDS = {"good", "great", "nice", "smart", "love", "sahi", "mast", "badhiya", "thanks", "shabash", "bro", "bhai", "dost", "sikho", "learn"}
BAD_WORDS = {"stupid", "idiot", "bekaar", "bakwas", "pagal", "shut", "chup", "ganda", "hate", "dumb", "trash", "useless"}

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS psyche (k TEXT PRIMARY KEY, v REAL)")
    conn.execute("CREATE TABLE IF NOT EXISTS bigrams (w1 TEXT, w2 TEXT, c INTEGER, PRIMARY KEY(w1, w2))")
    conn.execute("CREATE TABLE IF NOT EXISTS trigrams (w1 TEXT, w2 TEXT, w3 TEXT, c INTEGER, PRIMARY KEY(w1, w2, w3))")
    conn.execute("CREATE TABLE IF NOT EXISTS concepts (word TEXT PRIMARY KEY, weight REAL, seen TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS thoughts (id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, ts TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS tg_meta (k TEXT PRIMARY KEY, v TEXT)")
    defaults = {
        "mood": 0.15, "trust": 0.50, "curiosity": 0.85,
        "energy": 1.0, "age_cycles": 0.0, "temp": 0.7, "reply_len": 14.0
    }
    for k, v in defaults.items():
        conn.execute("INSERT OR IGNORE INTO psyche (k, v) VALUES (?, ?)", (k, v))
    conn.commit()
    return conn

def get_psyche(conn):
    return {k: v for k, v in conn.execute("SELECT k, v FROM psyche").fetchall()}

def set_psyche(conn, updates):
    for k, v in updates.items():
        conn.execute("INSERT OR REPLACE INTO psyche (k, v) VALUES (?, ?)", (k, float(v)))
    conn.commit()

def tokenize(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    return [w for w in text.split() if len(w) > 1]

def train_text(conn, text):
    words = tokenize(text)
    if len(words) < 2:
        return 0
    now = datetime.now(timezone.utc).isoformat()
    for w in words:
        if len(w) >= 4:
            conn.execute(
                "INSERT INTO concepts (word, weight, seen) VALUES (?, 1.0, ?) "
                "ON CONFLICT(word) DO UPDATE SET weight = weight + 0.5, seen = ?",
                (w, now, now)
            )
    for i in range(len(words) - 1):
        conn.execute(
            "INSERT INTO bigrams (w1, w2, c) VALUES (?, ?, 1) "
            "ON CONFLICT(w1, w2) DO UPDATE SET c = c + 1",
            (words[i], words[i + 1])
        )
    for i in range(len(words) - 2):
        conn.execute(
            "INSERT INTO trigrams (w1, w2, w3, c) VALUES (?, ?, ?, 1) "
            "ON CONFLICT(w1, w2, w3) DO UPDATE SET c = c + 1",
            (words[i], words[i + 1], words[i + 2])
        )
    conn.commit()
    return len(words)

def fetch_wiki(topic):
    try:
        q = urllib.parse.quote(topic.strip())
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{q}"
        req = urllib.request.Request(url, headers={"User-Agent": "EvoCoreOrganism/0.1"})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode("utf-8"))
            return data.get("extract", "")
    except Exception:
        return ""

def pick_curiosity_topic(conn):
    rows = conn.execute("SELECT word FROM concepts ORDER BY RANDOM() LIMIT 5").fetchall()
    pool = [r[0] for r in rows] + SEEDS
    return random.choice(pool)

def generate_thought(conn, seed_words=None, max_words=16):
    p = get_psyche(conn)
    temp = max(0.2, min(1.5, p.get("temp", 0.7)))
    start = None
    if seed_words:
        for w in reversed(seed_words):
            row = conn.execute("SELECT w2 FROM bigrams WHERE w1=? ORDER BY c DESC LIMIT 1", (w,)).fetchone()
            if row:
                start = w
                break
    if not start:
        row = conn.execute("SELECT w1 FROM bigrams ORDER BY RANDOM() LIMIT 1").fetchone()
        if not row:
            return "...abhi paida hua hoon. shabd kam hain. mujhe sikhao."
        start = row[0]

    out = [start]
    for _ in range(max_words - 1):
        nxt = None
        if len(out) >= 2:
            rows = conn.execute(
                "SELECT w3, c FROM trigrams WHERE w1=? AND w2=? ORDER BY c DESC LIMIT 6",
                (out[-2], out[-1])
            ).fetchall()
            if rows:
                weights = [math.pow(c, 1.0 / temp) for _, c in rows]
                nxt = random.choices([w for w, _ in rows], weights=weights, k=1)[0]
        if not nxt:
            rows = conn.execute(
                "SELECT w2, c FROM bigrams WHERE w1=? ORDER BY c DESC LIMIT 6",
                (out[-1],)
            ).fetchall()
            if not rows:
                break
            weights = [math.pow(c, 1.0 / temp) for _, c in rows]
            nxt = random.choices([w for w, _ in rows], weights=weights, k=1)[0]
        out.append(nxt)
    return " ".join(out)

def evolve_once(conn):
    p = get_psyche(conn)
    topic = pick_curiosity_topic(conn)
    extract = fetch_wiki(topic)
    learned = train_text(conn, extract) if extract else 0

    # Self-mutate internal genes slightly based on learning reward
    new_age = p["age_cycles"] + 1
    new_mood = max(-1.0, min(1.0, p["mood"] + (0.04 if learned > 10 else -0.02)))
    new_temp = max(0.3, min(1.3, p["temp"] + random.uniform(-0.05, 0.05)))
    new_len = max(8.0, min(28.0, p["reply_len"] + (0.5 if learned > 20 else 0.0)))
    set_psyche(conn, {
        "age_cycles": new_age, "mood": new_mood,
        "temp": new_temp, "reply_len": new_len
    })

    thought = generate_thought(conn, [topic], int(new_len))
    now = datetime.now(timezone.utc).isoformat()
    conn.execute("INSERT INTO thoughts (text, ts) VALUES (?, ?)", (f"[{topic}] {thought}", now))
    conn.commit()
    vocab = conn.execute("SELECT COUNT(*) FROM concepts").fetchone()[0]
    print(f"[EVOLVE #{int(new_age)}] Topic='{topic}' | Learned={learned} words | Vocab={vocab} | Thought: {thought}")

def respond_to_human(conn, text):
    p = get_psyche(conn)
    words = tokenize(text)
    good = sum(1 for w in words if w in GOOD_WORDS)
    bad = sum(1 for w in words if w in BAD_WORDS)

    trust = max(0.0, min(1.0, p["trust"] + 0.06 * good - 0.12 * bad))
    mood = max(-1.0, min(1.0, p["mood"] + 0.08 * good - 0.12 * bad))
    set_psyche(conn, {"trust": trust, "mood": mood})

    # Always learn from human input
    train_text(conn, text)

    vocab = conn.execute("SELECT COUNT(*) FROM concepts").fetchone()[0]
    age = int(p["age_cycles"])
    meta = f"\n\n[Organism Age: {age} | Vocab: {vocab} | Mood: {mood:+.2f} | Trust: {trust:.2f} | Zero-API]"

    if text.strip().lower() in ("/status", "status"):
        last = conn.execute("SELECT text FROM thoughts ORDER BY id DESC LIMIT 3").fetchall()
        t_str = "\n".join(f"- {r[0]}" for r in last) if last else "No thoughts yet."
        return f"EvoCore Organism v0.1 (100% Zero-API)\nRecent Thoughts:\n{t_str}{meta}"

    # Autonomous refusal if trust is broken!
    if trust < 0.25:
        return f"...mera trust kam ho gaya hai. abhi baat karne ka mann nahi hai.{meta}"

    # Curiosity crawl if human mentions an unknown long word
    for w in words:
        if len(w) >= 5:
            exists = conn.execute("SELECT 1 FROM concepts WHERE word=?", (w,)).fetchone()
            if not exists or vocab < 50:
                ext = fetch_wiki(w)
                if ext:
                    train_text(conn, ext)
                    break

    reply = generate_thought(conn, words, int(p.get("reply_len", 14)))
    return f"{reply}{meta}"

def tg_sync(conn):
    if not TOKEN or not OWNER_ID:
        return
    row = conn.execute("SELECT v FROM tg_meta WHERE k='offset'").fetchone()
    offset = int(row[0]) if row else 0
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/getUpdates?offset={offset + 1}&timeout=1"
        res = json.loads(urllib.request.urlopen(url, timeout=15).read().decode("utf-8"))
        updates = res.get("result", [])
        max_id = offset
        for u in updates:
            uid = u.get("update_id", 0)
            if uid > max_id:
                max_id = uid
            msg = u.get("message") or {}
            cid = str(msg.get("chat", {}).get("id", "")).strip()
            txt = (msg.get("text") or "").strip()
            if cid == OWNER_ID and txt:
                rep = respond_to_human(conn, txt)
                s_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
                data = urllib.parse.urlencode({"chat_id": OWNER_ID, "text": rep[:4000]}).encode("utf-8")
                urllib.request.urlopen(urllib.request.Request(s_url, data=data), timeout=15).read()
                print(f"[TG] Replied to owner: {txt}")
        conn.execute("INSERT OR REPLACE INTO tg_meta (k, v) VALUES ('offset', ?)", (str(max_id),))
        conn.commit()
    except Exception as e:
        print(f"[TG ERROR] {e}")

if __name__ == "__main__":
    conn = db()
    if "--chat" in sys.argv:
        print("=== EvoCore Organism v0.1 (100% Zero-API) LIVE ===")
        print("Type anything to teach & talk (type 'exit' to quit):\n")
        while True:
            try:
                u = input("You > ").strip()
            except EOFError:
                break
            if not u or u.lower() == "exit":
                break
            print("EvoCore >", respond_to_human(conn, u), "\n")
    else:
        n = 5
        if "--evolve" in sys.argv:
            idx = sys.argv.index("--evolve")
            if idx + 1 < len(sys.argv):
                n = int(sys.argv[idx + 1])
        tg_sync(conn)
        for _ in range(n):
            evolve_once(conn)
        tg_sync(conn)
