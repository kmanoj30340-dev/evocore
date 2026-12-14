import sqlite3
from datetime import datetime

DB_PATH = "evocore.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS knowledge (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        topic TEXT,
        source_url TEXT,
        content TEXT,
        created_at TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        version INTEGER,
        file_path TEXT,
        status TEXT,
        updated_at TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role TEXT,
        message TEXT,
        created_at TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS evolution_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        goal TEXT,
        critique TEXT,
        outcome TEXT,
        created_at TEXT
    )""")
    conn.commit()
    conn.close()

def save_knowledge(topic, url, content):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO knowledge (topic, source_url, content, created_at) VALUES (?, ?, ?, ?)",
              (topic.lower(), url, content, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def recall_knowledge(query):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    q = f"%{query.lower()}%"
    c.execute("SELECT topic, source_url, content FROM knowledge WHERE topic LIKE ? OR content LIKE ? ORDER BY id DESC LIMIT 5", (q, q))
    rows = c.fetchall()
    conn.close()
    return rows

def save_chat(role, message):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO chat_history (role, message, created_at) VALUES (?, ?, ?)",
              (role, message, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_recent_chats(limit=6):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT role, message FROM chat_history ORDER BY id DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return list(reversed(rows))

def log_skill(name, path, status="active"):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT version FROM skills WHERE name = ?", (name,))
    row = c.fetchone()
    ver = (row[0] + 1) if row else 1
    c.execute("""INSERT INTO skills (name, version, file_path, status, updated_at)
                 VALUES (?, ?, ?, ?, ?)
                 ON CONFLICT(name) DO UPDATE SET version=?, file_path=?, status=?, updated_at=?""",
              (name, ver, path, status, datetime.now().isoformat(), ver, path, status, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    return ver

def list_skills():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT name, version, status, updated_at FROM skills ORDER BY name")
    rows = c.fetchall()
    conn.close()
    return rows

def log_evolution(goal, critique, outcome):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO evolution_log (goal, critique, outcome, created_at) VALUES (?, ?, ?, ?)",
              (goal, critique, outcome, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_evolution_logs(limit=5):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT goal, outcome, created_at FROM evolution_log ORDER BY id DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return rows
