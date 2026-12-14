import tg_bridge
import sys
import os
import re
import time
import sqlite3
import py_compile
from datetime import datetime
import memory
import learner
import brain
import swarm
import self_mod

def init_escalations():
    conn = sqlite3.connect(memory.DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS escalations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        issue TEXT,
        fix_needed TEXT,
        created_at TEXT
    )""")
    conn.commit()
    conn.close()

def escalate_to_human(issue, fix_needed):
    ts = datetime.now().isoformat(timespec="seconds")
    conn = sqlite3.connect(memory.DB_PATH)
    conn.execute("INSERT INTO escalations (issue, fix_needed, created_at) VALUES (?, ?, ?)",
                 (issue, fix_needed, ts))
    conn.commit()
    conn.close()
    line = f"[{ts}] NEEDS HUMAN | Issue: {issue} | Suggested Fix: {fix_needed}\n"
    with open("NEEDS_HUMAN.log", "a") as f:
        f.write(line)
    print(f"\n[!] {line.strip()}\n")
    tg_bridge.send_alert(issue, fix_needed)

def audit_and_decide(cycle):
    skills = [f"{s[0]}(v{s[1]})" for s in memory.list_skills()]
    logs = [f"{g[:50]} -> {o[:40]}" for g, o, _ in memory.get_evolution_logs(4)]
    core_files = sorted(list(self_mod.CORE_FILES))

    prompt = (
        "You are EvoCore's Autonomous Self-Evolution Director.\n"
        "You have FULL permission to research the internet, invent new Python skills, upgrade existing skills, or upgrade your own core files.\n"
        f"Cycle: {cycle}\n"
        f"Core files: {', '.join(core_files)}\n"
        f"Current skills: {', '.join(skills) or 'None'}\n"
        f"Recent evolution history: {' | '.join(logs) or 'None'}\n\n"
        "Decide ONE concrete self-upgrade to make yourself stronger right now.\n"
        "Output ONLY in this exact format:\n"
        "===ACTION===\n"
        "(choose ONE: RESEARCH | NEW_SKILL | UPGRADE_SKILL | UPGRADE_CORE)\n"
        "===TARGET===\n"
        "(topic for RESEARCH, snake_case name for SKILL, or filename like learner.py for UPGRADE_CORE)\n"
        "===GOAL===\n"
        "(1-2 clear technical sentences describing what to learn, build, or upgrade)\n"
        "===END===\n"
    )
    raw = brain.call_llm(prompt, temperature=0.55, max_tokens=220)
    act = re.search(r"===ACTION===\s*([A-Z_]+)", raw)
    tgt = re.search(r"===TARGET===\s*(.+?)\s*(?:===GOAL===|$)", raw, re.S)
    gol = re.search(r"===GOAL===\s*(.+?)\s*(?:===END===|$)", raw, re.S)
    action = act.group(1).strip() if act else "NEW_SKILL"
    target = tgt.group(1).strip().splitlines()[0].strip() if tgt else "auto_optimizer"
    goal = gol.group(1).strip() if gol else "Build a fast pure-Python utility skill."
    return action, target, goal

def run_cycle(cycle):
    print(f"\n================ [EVOCORE AUTONOMOUS CYCLE #{cycle}] ================")
    action, target, goal = audit_and_decide(cycle)
    print(f"[DECISION] Action={action} | Target={target}\n[GOAL] {goal}")

    if action == "RESEARCH":
        res = learner.auto_research(target, limit=2)
        if not res:
            escalate_to_human(f"Web research failed for '{target}'", "Check internet or search block.")
        else:
            for t, u, prev in res:
                print(f"  + Learned: {u}\n    {prev}...")
            memory.log_evolution(f"RESEARCH {target}", "Auto-web", f"Learned {len(res)} pages")

    elif action == "NEW_SKILL":
        ok, skill = swarm.run_swarm(f"{target}: {goal}")
        if not ok:
            escalate_to_human(f"Skill '{skill}' failed 3 self-repair tries", "Review goal complexity or upgrade Cloud model size.")

    elif action == "UPGRADE_SKILL":
        path = os.path.join("skills", f"{target}.py")
        if os.path.exists(path):
            with open(path) as f:
                old = f.read()
            ok, msg = brain.autonomous_build(target, goal, existing_code=old, max_tries=3)
            if not ok:
                escalate_to_human(f"Upgrade failed for skill '{target}'", msg)
        else:
            ok, skill = swarm.run_swarm(f"{target}: {goal}")
            if not ok:
                escalate_to_human(f"Skill '{skill}' failed", "Check sandbox error log.")

    elif action == "UPGRADE_CORE":
        if target not in self_mod.CORE_FILES:
            target = "learner.py"
        ok, msg = self_mod.modify_core(target, goal)
        print(msg)
        if ok:
            try:
                py_compile.compile(target, doraise=True)
                print(f"[VERIFIED] '{target}' compiled cleanly!")
            except Exception as e:
                escalate_to_human(f"Core file '{target}' compile error after self-mod", f"Restore latest file from backups/ folder. Error: {e}")
        else:
            escalate_to_human(f"Core self-mod rejected for '{target}'", msg)
    else:
        swarm.run_swarm(goal)

def main():
    memory.init_db()
    init_escalations()
    print("=== EvoCore v1.0 AUTONOMOUS DAEMON LIVE ===")
    print("Full Self-Evolution ON (Open Web + Skills + Core Self-Mod). Stop: Ctrl+C")
    print("Human-only blockers will be logged in: ~/evocore/NEEDS_HUMAN.log\n")
    tg_bridge.check_and_reply()
    if '--cycles' in sys.argv:
        idx = sys.argv.index('--cycles')
        n = int(sys.argv[idx + 1]) if idx + 1 < len(sys.argv) else 2
        for i in range(1, n + 1):
            try:
                run_cycle(i)
            except Exception as e:
                escalate_to_human(f'Cloud Cycle #{i} error: {e}', 'Check API key or logs.')
            time.sleep(3)
        return
    if '--once' in sys.argv:
        run_cycle(1)
        return
    cycle = 1
    while True:
        try:
            run_cycle(cycle)
            cycle += 1
            print("\n[SLEEP] Next self-evolution cycle in 15s...")
            time.sleep(15)
        except KeyboardInterrupt:
            print("\n[STOPPED] Daemon paused by user.")
            break
        except Exception as e:
            escalate_to_human(f"Cycle #{cycle} runtime error: {e}", "Check Colab Cloud Brain URL / internet connection.")
            time.sleep(30)

if __name__ == "__main__":
    main()
