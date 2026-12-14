import re
import json
import memory
import learner
import brain

def run_swarm(mission):
    print(f"\n=== [SWARM STARTED] Mission: {mission} ===")

    # 1. RESEARCHER AGENT
    print("[1/3 RESEARCHER] Checking memory + web...")
    kb = memory.recall_knowledge(mission.split()[0])
    if not kb:
        try:
            found = learner.auto_research(mission, limit=1)
            for t, u, _ in found:
                print(f"  + Learned from web: {t} ({u})")
        except Exception as e:
            print(f"  ! Offline mode (web skipped): {e}")
    kb = memory.recall_knowledge(mission.split()[0])
    context = kb[0][2][:400] if kb else "Use core CS/Python knowledge."

    # 2. ARCHITECT AGENT
    print("[2/3 ARCHITECT] Designing skill blueprint...")
    arch_prompt = (
        "You are EvoCore Architect. Design ONE compact, high-value Python skill for this mission.\n"
        f"Mission: {mission}\nContext: {context}\n"
        "Return ONLY JSON: {\"skill_name\": \"snake_case_name\", \"spec\": \"clear 2-line technical spec\"}"
    )
    raw_arch = brain.call_llm(arch_prompt, temperature=0.3, max_tokens=200)
    plan = brain.extract_json(raw_arch)
    skill_name = re.sub(r"[^a-z0-9_]", "_", plan["skill_name"].lower())[:24] or "evolved_tool"
    spec = plan["spec"]
    print(f"  -> Blueprint: {skill_name} | {spec}")

    # 3. CRITIC AGENT
    print("[3/3 CRITIC] Finding edge cases & flaws...")
    crit_prompt = (
        "You are EvoCore Critic. List 2 critical edge cases or speed traps to avoid in this Python skill.\n"
        f"Skill: {skill_name}\nSpec: {spec}\nReply in 2 short bullet points."
    )
    critique = brain.call_llm(crit_prompt, temperature=0.3, max_tokens=150).strip()
    print(f"  -> Critique:\n{critique}")

    # 4. EVOLVER EXECUTION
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
        mission = brain.call_llm(idea_prompt, temperature=0.7, max_tokens=80).strip()
        run_swarm(mission)
