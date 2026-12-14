import os, json, sqlite3
from datetime import datetime, timezone

DB_PATH = "evocore.db"

def fetch_table(conn, table, limit=12):
    try:
        cur = conn.execute(f"SELECT * FROM {table} ORDER BY rowid DESC LIMIT {limit}")
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]
    except Exception:
        return []

def main():
    skills = []
    if os.path.isdir("skills"):
        skills = sorted([f[:-3] for f in os.listdir("skills") if f.endswith(".py") and not f.startswith("_")])

    conn = sqlite3.connect(DB_PATH)
    logs = fetch_table(conn, "evolution_log", 12)
    knowledge = fetch_table(conn, "knowledge", 12)
    try:
        total_cycles = conn.execute("SELECT COUNT(*) FROM evolution_log").fetchone()[0]
    except Exception:
        total_cycles = len(logs)
    conn.close()

    state = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "total_cycles": total_cycles,
        "total_skills": len(skills),
        "skills": skills,
        "recent_evolution": logs,
        "recent_knowledge": knowledge,
    }
    with open("state.json", "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
    print(f"[STATE SYNC] Exported state.json ({len(skills)} skills, {total_cycles} cycles)")

if __name__ == "__main__":
    main()
