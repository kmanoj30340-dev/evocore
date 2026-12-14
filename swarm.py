import re
import memory
import learner
import brain

def run_swarm(mission):
    print(f"\n=== [SWARM STARTED] Mission: {mission} ===")

    print("[1/3 RESEARCHER] Checking memory + web...")
    kb = memory.recall_knowledge(mission.split()[0])
    if not kb:
        try:
            found = learner.auto_research(mission, limit=1)
            for t, u, _ in found:
                print(f"  + Learned from web: {t} ({u})")
        except Exception as e:
            print(f"  ! Web skipped: {e}")
    kb = memory.recall_knowledge(mission.split()[0])
    context = kb[0][2][:400] if kb else "Use core CS/Python knowledge."

    print("[2/3 ARCHITECT] Designing skill blueprint...")
    arch_prompt = (
        "You are EvoCore Architect. Design ONE compact, high-value Python skill for this mission.\n"
        f"Mission: {mission}\nContext: {context}\n"
        "Output ONLY in this exact format:\n"
        "===NAME===\nsnake_case_skill_name\n===SPEC===\nclear 2-line technical spec\n===END==="
    )
    raw_arch = brain.call_llm(arch_prompt, temperature=0.3, max_tokens=2000)
    nm = re.search(r"===NAME===\s*([a-zA-Z0-9_]+)", raw_arch)
    sp = re.search(r"===SPEC===\s*(.+?)(?:===END===|$)", raw_arch, re.S)
    skill_name = re.sub(r"[^a-z0-9_]", "_", (nm.group(1) if nm else mission[:20]).lower())[:24].strip("_") or "evolved_tool"
    spec = sp.group(1).strip() if sp else mission
    print(f"  -> Blueprint: {skill_name} | {spec}")

    print("[3/3 CRITIC] Finding edge cases & flaws...")
    crit_prompt = (
        "You are EvoCore Critic. List 2 critical edge cases or speed traps to avoid in this Python skill.\n"
        f"Skill: {skill_name}\nSpec: {spec}\nReply in 2 short bullet points."
    )
    critique = brain.call_llm(crit_prompt, temperature=0.3, max_tokens=1500).strip()
    print(f"  -> Critique:\n{critique}")

    full_goal = f"{spec}\nCritic constraints to handle:\n{critique}"
    ok, outcome = brain.autonomous_build(skill_name, full_goal, max_tries=3)
    memory.log_evolution(mission, critique, outcome)
    print(f"=== [SWARM COMPLETE] {outcome} ===\n")
    return ok, skill_name

def auto_evolve(cycles=2):
    for i in range(1, cycles + 1):
        skills = [s[0] for s in memory.list_skills()]
        print(f"\n>>> [AUTO-EVOLUTION CYCLE {i}/{cycles}] <<<")
        idea_prompt = (
            "You are EvoCore's Autonomous Self-Evolution Engine.\n"
            f"Current skills: {', '.join(skills) or 'None'}\n"
            "Propose ONE genuinely useful new algorithmic, data-analysis, compression, or reasoning Python skill "
            "that is NOT in Current skills. Reply in ONE short sentence only."
        )
        mission = brain.call_llm(idea_prompt, temperature=0.7, max_tokens=1000).strip()
        run_swarm(mission)
