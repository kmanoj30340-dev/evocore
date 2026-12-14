import ast
import os
import sys
import subprocess
import importlib.util
import memory

BLOCKED_CALLS = {"system", "popen", "rmtree", "remove", "unlink"}

def verify_ast(code):
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return False, f"Syntax error: {e}"
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in BLOCKED_CALLS:
            return False, f"Blocked unsafe call: {node.attr}"
    return True, "AST verified"

def test_in_sandbox(code, test_code):
    tmp_file = "_sandbox_test.py"
    with open(tmp_file, "w") as f:
        f.write(code + "\n\n# --- SANDBOX TEST ---\n" + test_code + "\n")
    try:
        res = subprocess.run([sys.executable, tmp_file], capture_output=True, text=True, timeout=5)
        passed = (res.returncode == 0)
        output = res.stdout.strip() or res.stderr.strip()
    except subprocess.TimeoutExpired:
        passed, output = False, "Sandbox timeout (possible infinite loop)"
    finally:
        if os.path.exists(tmp_file):
            os.remove(tmp_file)
    return passed, output

def evolve_skill(name, code, test_code):
    ok, msg = verify_ast(code)
    if not ok:
        return False, f"[REJECTED AST] {msg}"
    passed, out = test_in_sandbox(code, test_code)
    if not passed:
        return False, f"[REJECTED SANDBOX] {out}"
    os.makedirs("skills", exist_ok=True)
    path = os.path.join("skills", f"{name}.py")
    with open(path, "w") as f:
        f.write(code)
    ver = memory.log_skill(name, path, "active")
    return True, f"[EVOLVED] Skill '{name}' v{ver} deployed! Test output: {out}"

def run_skill(name, *args):
    path = os.path.join("skills", f"{name}.py")
    if not os.path.exists(path):
        return f"Skill '{name}' not found."
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.run(*args)
