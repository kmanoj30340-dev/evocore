import os, sys, re, ast, html, json, math, random, shutil, sqlite3, difflib, importlib.util
import urllib.request, urllib.parse
from datetime import datetime, timezone

DB_PATH = "organism_brain.db"
CFG_PATH = "organism_config.json"
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
OWNER_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
UA = "Mozilla/5.0 (compatible; EvoCoreResearch/0.5)"

DEFAULT_CFG = {
    "max_pages": 2,
    "summary_sentences": 4,
    "min_sent_len": 45,
    "age_cycles": 0,
    "topics": ["artificial intelligence", "quantum computing", "python optimization", "space exploration", "physics"]
}

def load_cfg():
    if os.path.exists(CFG_PATH):
        try:
            data = json.load(open(CFG_PATH, encoding="utf-8"))
            for k, v in DEFAULT_CFG.items():
                data.setdefault(k, v)
            return data
        except Exception:
            pass
    save_cfg(DEFAULT_CFG)
    return dict(DEFAULT_CFG)

def save_cfg(cfg):
    os.makedirs("backups", exist_ok=True)
    if os.path.exists(CFG_PATH):
        shutil.copy2(CFG_PATH, "backups/organism_config.bak.json")
    with open(CFG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS research (id INTEGER PRIMARY KEY AUTOINCREMENT, query TEXT, summary TEXT, sources TEXT, ts TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS tg_meta (k TEXT PRIMARY KEY, v TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS taught (trigger TEXT PRIMARY KEY, reply TEXT)")
    conn.commit()
    return conn

def tg_send(text):
    if not TOKEN or not OWNER_ID:
        return False
    try:
        s_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        data = urllib.parse.urlencode({"chat_id": OWNER_ID, "text": text[:4000]}).encode("utf-8")
        urllib.request.urlopen(urllib.request.Request(s_url, data=data), timeout=15).read()
        return True
    except Exception as e:
        print(f"[TG SEND ERROR] {e}")
        return False

def http_get(url, timeout=10):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="ignore")

def clean_html(raw):
    raw = re.sub(r"(?is)<(script|style|noscript|header|footer|nav).*?>.*?</\1>", " ", raw)
    text = re.sub(r"(?s)<[^>]+>", " ", raw)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()

def ddg_search(query, limit=4):
    results = []
    try:
        q = urllib.parse.quote_plus(query)
        page = http_get(f"https://html.duckduckgo.com/html/?q={q}", timeout=12)
        links = re.findall(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', page)
        snips = re.findall(r'class="result__snippet"[^>]*>(.*?)</(?:a|div)>', page)
        for i, (href, title) in enumerate(links[:limit]):
            if "uddg=" in href:
                href = urllib.parse.unquote(href.split("uddg=")[1].split("&")[0])
            snip = clean_html(snips[i]) if i < len(snips) else ""
            results.append({"title": clean_html(title), "url": href, "snippet": snip})
    except Exception:
        pass
    return results

def wiki_summary(query):
    try:
        q = urllib.parse.quote(query.strip())
        data = json.loads(http_get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{q}", timeout=8))
        return data.get("extract", ""), data.get("content_urls", {}).get("desktop", {}).get("page", "")
    except Exception:
        return "", ""

def extractive_summary(query, corpus, max_sents=4, min_len=45):
    q_words = set(re.findall(r"[a-z0-9]{3,}", query.lower()))
    sents = re.split(r"(?<=[.!?])\s+", corpus)
    scored, seen = [], set()
    for s in sents:
        s = s.strip()
        if len(s) < min_len or len(s) > 350:
            continue
        key = s[:60].lower()
        if key in seen:
            continue
        seen.add(key)
        words = re.findall(r"[a-z0-9]{3,}", s.lower())
        if not words:
            continue
        overlap = sum(1 for w in words if w in q_words)
        score = (overlap * 3.0) / math.sqrt(len(words)) + (0.2 if len(s) < 220 else 0.0)
        if score > 0.3:
            scored.append((score, s))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [s for _, s in scored[:max_sents]]

def research_query(conn, query, cfg):
    corpus_parts, sources = [], []
    w_text, w_url = wiki_summary(query)
    if w_text:
        corpus_parts.append(w_text)
        if w_url:
            sources.append(w_url)

    hits = ddg_search(query, limit=4)
    for h in hits:
        if h["snippet"]:
            corpus_parts.append(h["snippet"])
        if h["url"].startswith("http"):
            sources.append(h["url"])

    fetched = 0
    for h in hits:
        if fetched >= cfg["max_pages"]:
            break
        u = h["url"]
        if not u.startswith("http") or "wikipedia.org" in u:
            continue
        try:
            txt = clean_html(http_get(u, timeout=8))
            if len(txt) > 300:
                corpus_parts.append(txt[:5000])
                fetched += 1
        except Exception:
            continue

    corpus = " ".join(corpus_parts)
    top_sents = extractive_summary(query, corpus, cfg["summary_sentences"], cfg["min_sent_len"])
    summary = "\n".join(f"- {s}" for s in top_sents) if top_sents else "Is topic par clean web text nahi mila — thoda specific keyword try karo."

    uniq_src = list(dict.fromkeys(sources))[:3]
    now = datetime.now(timezone.utc).isoformat()
    conn.execute("INSERT INTO research (query, summary, sources, ts) VALUES (?, ?, ?, ?)", (query, summary, json.dumps(uniq_src), now))
    conn.commit()
    return summary, uniq_src

def self_tune(cfg, hit_count):
    cfg["age_cycles"] = cfg.get("age_cycles", 0) + 1
    if hit_count < 2 and cfg["max_pages"] < 4:
        cfg["max_pages"] += 1
    elif hit_count >= 4 and cfg["max_pages"] > 2:
        cfg["max_pages"] -= 1
    save_cfg(cfg)

def self_write_plugin(topic, summary, srcs):
    os.makedirs("plugins", exist_ok=True)
    os.makedirs("backups", exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "_", topic.lower()).strip("_")[:32] or "general"
    path = os.path.join("plugins", f"topic_{slug}.py")
    if os.path.exists(path):
        shutil.copy2(path, os.path.join("backups", f"topic_{slug}.bak.py"))
    py_src = (
        "# Auto-generated by EvoCore Organism\n"
        f"TOPIC = {json.dumps(topic)}\n"
        f"SUMMARY = {json.dumps(summary)}\n"
        f"SOURCES = {json.dumps(srcs)}\n\n"
        "def get_answer():\n"
        "    src = '\\n'.join(SOURCES) if SOURCES else 'None'\n"
        "    return f'[Plugin: {TOPIC}]\\n\\n{SUMMARY}\\n\\nSources:\\n{src}'\n"
    )
    ast.parse(py_src)
    with open(path, "w", encoding="utf-8") as f:
        f.write(py_src)
    return path

def run_matching_plugin(text):
    if not os.path.isdir("plugins"):
        return None
    slug = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:32]
    path = os.path.join("plugins", f"topic_{slug}.py")
    if not os.path.exists(path):
        return None
    try:
        spec = importlib.util.spec_from_file_location(f"topic_{slug}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.get_answer()
    except Exception:
        return None

def fuzzy_taught_recall(conn, low):
    rows = conn.execute("SELECT trigger, reply FROM taught").fetchall()
    if not rows:
        return None
    in_words = set(re.findall(r"[a-z0-9]+", low))
    best_score, best_reply = 0.0, None
    for trig, rep in rows:
        if low == trig:
            return rep
        t_words = set(re.findall(r"[a-z0-9]+", trig))
        seq = difflib.SequenceMatcher(None, low, trig).ratio()
        overlap = (len(in_words & t_words) / max(1, len(t_words))) if t_words else 0.0
        score = max(seq, overlap * 0.9 if len(trig) >= 3 else 0.0)
        if score > best_score:
            best_score, best_reply = score, rep
    return best_reply if best_score >= 0.65 else None

def verify_self_code():
    try:
        ast.parse(open(__file__, encoding="utf-8").read())
        return True
    except SyntaxError:
        return False

def answer(conn, text):
    cfg = load_cfg()
    low = text.strip().lower()

    if low.startswith("teach:") and "=" in text:
        body = text.split(":", 1)[1]
        trig, rep = [x.strip() for x in body.split("=", 1)]
        if trig and rep:
            conn.execute("INSERT OR REPLACE INTO taught (trigger, reply) VALUES (?, ?)", (trig.lower(), rep))
            conn.commit()
            return f"Seekh liya bhai! Ab '{trig}' (ya milte-julte words) par jawab dunga: {rep}"

    if low in ("/taught", "taught"):
        rows = conn.execute("SELECT trigger, reply FROM taught").fetchall()
        if not rows:
            return "Abhi tak kuch teach nahi kiya hai. Aise sikhao: teach: hello = Haan bhai bol"
        return "Mere seekhe hue replies:\n" + "\n".join(f"- {k} -> {v}" for k, v in rows)

    if low in ("/plugins", "plugins"):
        files = sorted(f for f in os.listdir("plugins") if f.endswith(".py")) if os.path.isdir("plugins") else []
        body = "\n".join(f"- {f}" for f in files) if files else "None yet."
        return f"Self-written Python plugins ({len(files)}):\n{body}"

    if low in ("/status", "status"):
        cnt = conn.execute("SELECT COUNT(*) FROM research").fetchone()[0]
        t_cnt = conn.execute("SELECT COUNT(*) FROM taught").fetchone()[0]
        return f"EvoCore Organism v0.5 (Zero-API)\nCycles: {cfg['age_cycles']} | Researched: {cnt} | Taught: {t_cnt}\nSelf-Code AST: {'OK' if verify_self_code() else 'ERR'}"

    taught_hit = fuzzy_taught_recall(conn, low)
    if taught_hit:
        return taught_hit

    plug_hit = run_matching_plugin(text)
    if plug_hit:
        return plug_hit

    summary, srcs = research_query(conn, text, cfg)
    if srcs:
        self_write_plugin(text, summary, srcs)
    self_tune(cfg, len(srcs))
    src_txt = "\n".join(srcs) if srcs else "None"
    return f"Research: {text}\n\n{summary}\n\nSources:\n{src_txt}"

def tg_sync(conn):
    if not TOKEN or not OWNER_ID:
        return
    row = conn.execute("SELECT v FROM tg_meta WHERE k='offset'").fetchone()
    offset = int(row[0]) if row else 0
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/getUpdates?offset={offset + 1}&timeout=1"
        res = json.loads(urllib.request.urlopen(url, timeout=15).read().decode("utf-8"))
        max_id = offset
        for u in res.get("result", []):
            uid = u.get("update_id", 0)
            if uid > max_id:
                max_id = uid
            msg = u.get("message") or {}
            cid = str(msg.get("chat", {}).get("id", "")).strip()
            txt = (msg.get("text") or "").strip()
            if cid == OWNER_ID and txt:
                rep = answer(conn, txt)
                tg_send(rep)
                print(f"[TG] Answered: {txt}")
        conn.execute("INSERT OR REPLACE INTO tg_meta (k, v) VALUES ('offset', ?)", (str(max_id),))
        conn.commit()
    except Exception as e:
        print(f"[TG ERROR] {e}")

if __name__ == "__main__":
    conn = db()
    if "--chat" in sys.argv:
        print("=== EvoCore Organism v0.5 (Zero-API + Fuzzy Recall + Proactive TG) ===")
        while True:
            try:
                u = input("You > ").strip()
            except EOFError:
                break
            if not u or u.lower() == "exit":
                break
            print("\n" + answer(conn, u) + "\n")
    else:
        tg_sync(conn)
        cfg = load_cfg()
        topic = random.choice(cfg["topics"])
        s, srcs = research_query(conn, topic, cfg)
        p_file = self_write_plugin(topic, s, srcs) if srcs else None
        if p_file:
            print(f"[SELF-CODE] Generated {p_file}")
        new_words = [w for w in re.findall(r"[A-Za-z]{6,}", s) if w.lower() not in [t.lower() for t in cfg["topics"]]]
        picked_next = random.choice(new_words).lower() if new_words else None
        if picked_next:
            cfg["topics"] = (cfg["topics"] + [picked_next])[-30:]
        self_tune(cfg, len(srcs))
        print(f"[AUTO RESEARCH] {topic} -> {len(srcs)} sources | Topics={len(cfg['topics'])}")

        # Khud se Telegram par message bhejna (har 3rd cycle me)
        if cfg["age_cycles"] % 3 == 1:
            msg = (
                f"Bhai, abhi maine khud internet par '{topic}' padha (Cycle #{cfg['age_cycles']}).\n\n"
                f"{s[:900]}\n\n"
                f"Plugin: {p_file or 'none'}\n"
                f"Naya word mila: '{picked_next or 'none'}' — agle cycle me ispar research karun ya tu koi topic bhejega?"
            )
            if tg_send(msg):
                print("[TG] Proactive message sent to owner!")
        tg_sync(conn)
