import os
import re
import ast
import shutil
from datetime import datetime
import brain
import evolver
import memory

CORE_FILES = {"kernel.py", "brain.py", "learner.py", "swarm.py", "memory.py"}

def modify_core(filename, instruction):
    if filename not in CORE_FILES or not os.path.exists(filename):
        return False, f"[BLOCKED] Sirf EvoCore core files modify ho sakti hain: {', '.join(sorted(CORE_FILES))}"

    with open(filename, "r") as f:
        old_code = f.read()

    os.makedirs("backups", exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    bak_path = os.path.join("backups", f"{filename}.{ts}.bak")
    shutil.copy2(filename, bak_path)

    prompt = (
        f"You are EvoCore Self-Modifier. Rewrite '{filename}' to apply this exact upgrade:\n"
        f"Upgrade: {instruction}\n"
        "Keep all existing working functions intact. Output ONLY the complete valid Python file inside:\n"
        "===CODE===\n<full python code>\n===END===\n\n"
        f"Current {filename}:\n{old_code}"
    )
    print(f"[SELF-MOD] Rewriting core file '{filename}' (backup saved at {bak_path})...")
    raw = brain.call_llm(prompt, temperature=0.15, max_tokens=1200)
    clean = re.sub(r"```(?:python)?", "", raw).replace("```", "").strip()
    m = re.search(r"===CODE===(.*?)(?:===END===|$)", clean, re.S)
    new_code = m.group(1).strip() if m else clean

    ok, msg = evolver.verify_ast(new_code)
    if not ok:
        return False, f"[ROLLBACK] AST verify failed ({msg}). Original '{filename}' safe hai."

    with open(filename, "w") as f:
        f.write(new_code + "\n")
    memory.log_evolution(f"SELF-MOD {filename}: {instruction}", "AST Verified", "SUCCESS")
    return True, f"[CORE UPGRADED] '{filename}' successfully self-modified! (Backup: {bak_path}). Restart kernel.py to load changes."
