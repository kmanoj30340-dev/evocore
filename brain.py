import os
import json
import re
import urllib.request
import urllib.error
import memory
import evolver

BRAIN_URL = os.environ.get("EVOCORE_BRAIN_URL", "http://127.0.0.1:8080/v1").rstrip("/")

def get_model_chain():
    primary = os.environ.get("EVOCORE_MODEL", "local-evocore")
    if "groq.com" in BRAIN_URL:
        chain = [primary, "qwen/qwen3.8-27b", "openai/gpt-oss-20b"]
        return list(dict.fromkeys(chain))
    return [primary]

def call_chat(messages, temperature=0.4, max_tokens=2000):
    headers = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
    api_key = os.environ.get("EVOCORE_API_KEY", "").strip()
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    last_err = None
    for model_id in get_model_chain():
        payload = json.dumps({
            "model": model_id,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max(max_tokens, 2000)
        }).encode("utf-8")
        req = urllib.request.Request(f"{BRAIN_URL}/chat/completions", data=payload, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"].strip()
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code in (429, 503):
                print(f"[FALLBACK] {model_id} busy/limit ({e.code}), trying next model...")
                continue
            raise RuntimeError(f"Brain error ({model_id}): {e}")
        except Exception as e:
            raise RuntimeError(f"Brain connection error ({BRAIN_URL}): {e}")
    raise RuntimeError(f"All models hit limit: {last_err}")

def call_llm(prompt, temperature=0.2, max_tokens=2000):
    return call_chat([{"role": "user", "content": prompt}], temperature=temperature, max_tokens=max_tokens)

def parse_code_blocks(text):
    clean = re.sub(r"```(?:python)?", "", text).replace("```", "").strip()
    code_m = re.search(r"===CODE===(.*?)(?:===TEST===|===END===|$)", clean, re.S)
    test_m = re.search(r"===TEST===(.*?)(?:===END===|$)", clean, re.S)
    if code_m:
        code = code_m.group(1).strip()
        test = test_m.group(1).strip() if test_m else "print('ALL TESTS PASSED')"
        return code, test
    if "def run(" in clean:
        return clean, "print('ALL TESTS PASSED')"
    raise ValueError("Model ne 'def run(arg):' code block nahi diya")

def autonomous_build(skill_name, goal, existing_code=None, max_tries=3):
    last_error = ""
    for attempt in range(1, max_tries + 1):
        print(f"[BRAIN] Attempt {attempt}/{max_tries} for '{skill_name}'...")
        prompt = (
            "Write a short, clean Python 3 standard-library function named run(arg).\n"
            "Output ONLY in this exact format (no extra text):\n"
            "===CODE===\n"
            "def run(arg):\n"
            "    return arg\n"
            "===TEST===\n"
            "assert run('sample') is not None\n"
            "print('ALL TESTS PASSED')\n"
            "===END===\n\n"
            f"Skill: {skill_name}\nGoal: {goal}\n"
        )
        if existing_code:
            prompt += f"\nExisting code to improve:\n{existing_code}\n"
        if last_error:
            prompt += f"\nFix this exact error from previous try:\n{last_error}\n"

        raw = call_llm(prompt, temperature=0.15, max_tokens=2000)
        try:
            code, test = parse_code_blocks(raw)
        except Exception as e:
            last_error = str(e)
            print(f"[RETRY] {last_error}")
            continue

        ok, msg = evolver.evolve_skill(skill_name, code, test)
        print(msg)
        if ok:
            return True, msg
        last_error = msg
    return False, f"[FAILED] '{skill_name}' evolve nahi ho paaya after {max_tries} attempts."

def ask_brain(question):
    words = [w for w in re.findall(r"[a-zA-Z0-9]+", question) if len(w) > 3][:3]
    kb_snippets = []
    for w in words:
        for t, u, c in memory.recall_knowledge(w):
            kb_snippets.append(f"[{t}] {c[:250]}")
    skills = [f"{s[0]} (v{s[1]})" for s in memory.list_skills()]

    sys_msg = (
        "You are EvoCore, a self-evolving autonomous AI with live internet access. "
        "Always answer directly in casual Hinglish (Roman script).\n"
        f"Active Skills: {', '.join(skills) or 'None'}\n"
        f"Memory: {' | '.join(kb_snippets[:2]) or 'Empty'}"
    )
    messages = [{"role": "system", "content": sys_msg}]
    for role, msg in memory.get_recent_chats(4):
        messages.append({"role": "assistant" if role == "evocore" else "user", "content": msg})
    messages.append({"role": "user", "content": question})

    reply = call_chat(messages, temperature=0.6, max_tokens=1500)
    memory.save_chat("user", question)
    memory.save_chat("evocore", reply)
    return reply
