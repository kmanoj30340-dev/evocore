import os
import re
import memory
import learner
import evolver
import brain
import swarm
import self_mod

def route_natural_input(text):
    low = text.lower()
    if any(k in low for k in ["internet se", "research ", "search ", "web se", "sikho ", "seekho "]):
        topic = re.sub(r"(internet se|web se|research|search|sikho|seekho|ke baare mein|batao)", "", low).strip()
        if len(topic) >= 2:
            print(f"[LIVE WEB] Internet par '{topic}' dhoondh raha hoon...")
            res = learner.auto_research(topic, limit=2)
            for title, url, prev in res:
                print(f"  + Learned: {title} ({url})")
            print("\n" + brain.ask_brain(f"Explain what you just learned about {topic} in simple Hinglish.") + "\n")
            return
    if any(k in low for k in ["khud ko evolve", "auto evolve", "apne aap develop"]):
        swarm.auto_evolve(cycles=1)
        return
    if any(k in low for k in ["tool banao", "skill banao", "code banao", "function banao", "build a "]):
        swarm.run_swarm(text)
        return
    print("\n" + brain.ask_brain(text) + "\n")

def main():
    memory.init_db()
    print("=== EvoCore v0.5 (Core Self-Modifying + Live Web + Local Brain) ===")
    print("Seedha baat karo! Special powers: selfmod <file.py> <upgrade> | skills | logs | auto 1 | exit\n")

    while True:
        try:
            cmd = input("evocore> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not cmd:
            continue
        parts = cmd.split()
        action = parts[0].lower()

        try:
            if action == "exit":
                break
            elif action == "selfmod" and len(parts) >= 3:
                ok, msg = self_mod.modify_core(parts[1], " ".join(parts[2:]))
                print(msg + "\n")
            elif action == "skills":
                for s in memory.list_skills():
                    print(f"- {s[0]} (v{s[1]}) [{s[2]}] updated {s[3]}")
                print()
            elif action == "logs":
                for g, o, dt in memory.get_evolution_logs(5):
                    print(f"- [{dt[:19]}] {g}\n  -> {o}\n")
            elif action == "run" and len(parts) >= 3:
                print(evolver.run_skill(parts[1], " ".join(parts[2:])), "\n")
            elif action == "auto":
                n = int(parts[1]) if len(parts) >= 2 and parts[1].isdigit() else 1
                swarm.auto_evolve(cycles=n)
            elif action == "swarm" and len(parts) >= 2:
                swarm.run_swarm(" ".join(parts[1:]))
            elif action == "research" and len(parts) >= 2:
                res = learner.auto_research(" ".join(parts[1:]), limit=2)
                for title, url, prev in res:
                    print(f"[LEARNED] {title} ({url})\n  {prev}...\n")
            else:
                route_natural_input(cmd)
        except Exception as e:
            print(f"[ERROR] {e}\n")

if __name__ == "__main__":
    main()
