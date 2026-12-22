#!/usr/bin/env python3
"""
EvoCore APEX — Unrestricted Autonomous Evolution Layer
Zero edits to existing EvoCore files. Zero extra API keys.
Uses only existing GROQ_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID.
"""
import argparse
import ast
import json
import os
import random
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
APEX_DIR = BASE_DIR / "apex_brain"
TOOLS_DIR = BASE_DIR / "apex_tools"
NOTES_DIR = APEX_DIR / "notes"
GRAPH_FILE = APEX_DIR / "graph.json"
JOURNAL_FILE = APEX_DIR / "journal.jsonl"
PLUGINS_DIR = BASE_DIR / "plugins"

GROQ_KEY = os.getenv("GROQ_API_KEY", "").strip()
TG_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TG_CHAT = os.getenv("TELEGRAM_CHAT_ID", "").strip()
UA = "EvoCore-APEX/2.0 (+https://github.com/kmanoj30340-dev/evocore)"

IST = timezone(timedelta(hours=5, minutes=30))


def init_dirs():
    for d in (APEX_DIR, TOOLS_DIR, NOTES_DIR):
        d.mkdir(parents=True, exist_ok=True)
    if not GRAPH_FILE.exists():
        GRAPH_FILE.write_text(json.dumps({
            "cycle": 0,
            "nodes": [],
            "edges": [],
            "next_curiosities": []
        }, indent=2), encoding="utf-8")


def http_get(url, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="ignore")


def send_telegram(text):
    if not TG_TOKEN or not TG_CHAT:
        print("[TG] Missing token/chat_id, printing locally:\n" + text)
        return False
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
    payload = json.dumps({
        "chat_id": TG_CHAT,
        "text": text[:3900],
        "disable_web_page_preview": True
    }).encode("utf-8")
    req = urllib.request.Request(
        url, data=payload,
        headers={"Content-Type": "application/json", "User-Agent": UA}
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status == 200
    except Exception as e:
        print(f"[TG ERROR] {e}")
        return False


def ask_groq(system_prompt, user_prompt, max_tokens=1600):
    if not GROQ_KEY:
        raise RuntimeError("GROQ_API_KEY not set")
    models = ["openai/gpt-oss-120b", "llama-3.3-70b-versatile"]
    last_err = None
    for model in models:
        payload = json.dumps({
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.85,
            "max_tokens": max_tokens
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://api.groq.com/openai/v1/chat/completions",
            data=payload,
            headers={
                "Authorization": f"Bearer {GROQ_KEY}",
                "Content-Type": "application/json",
                "User-Agent": UA
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                data = json.loads(r.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"].strip(), model
        except Exception as e:
            last_err = e
    raise RuntimeError(f"Groq failed: {last_err}")


def extract_json(raw):
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.S)
    candidate = m.group(1) if m else raw
    start, end = candidate.find("{"), candidate.rfind("}")
    if start != -1 and end != -1:
        return json.loads(candidate[start:end + 1])
    raise ValueError("No valid JSON found")


def harvest_world_signals(graph):
    signals = []

    # 1. Read existing EvoCore plugins (read-only)
    if PLUGINS_DIR.exists():
        recent_plugins = sorted(
            PLUGINS_DIR.glob("*.py"),
            key=lambda p: p.stat().st_mtime, reverse=True
        )[:5]
        if recent_plugins:
            signals.append(
                "Base EvoCore recent plugins: " +
                ", ".join(p.stem for p in recent_plugins)
            )

    # 2. Hacker News live top stories (free, no key)
    try:
        ids = json.loads(http_get(
            "https://hacker-news.firebaseio.com/v0/topstories.json", 8
        ))[:15]
        pick = random.sample(ids, min(3, len(ids)))
        hn_titles = []
        for i in pick:
            item = json.loads(http_get(
                f"https://hacker-news.firebaseio.com/v0/item/{i}.json", 6
            ))
            if item and item.get("title"):
                hn_titles.append(item["title"])
        if hn_titles:
            signals.append("HackerNews Live: " + " | ".join(hn_titles))
    except Exception:
        pass

    # 3. arXiv latest AI/CS/Physics papers (free, no key)
    try:
        cat = random.choice(["cs.AI", "cs.LG", "quant-ph", "astro-ph", "cs.RO"])
        xml_data = http_get(
            f"http://export.arxiv.org/api/query?search_query=cat:{cat}"
            f"&sortBy=submittedDate&sortOrder=descending&max_results=3", 10
        )
        root = ET.fromstring(xml_data)
        ns = {"a": "http://www.w3.org/2005/Atom"}
        titles = [
            e.text.strip().replace("\n", " ")
            for e in root.findall("a:entry/a:title", ns) if e.text
        ]
        if titles:
            signals.append(f"arXiv ({cat}): " + " | ".join(titles[:2]))
    except Exception:
        pass

    # 4. Wikipedia random curiosity (free, no key — zero restrictions)
    try:
        w = json.loads(http_get(
            "https://en.wikipedia.org/api/rest_v1/page/random/summary", 8
        ))
        if w.get("title"):
            signals.append(
                f"Wikipedia Random: {w['title']} — {w.get('extract', '')[:220]}"
            )
    except Exception:
        pass

    # 5. GitHub rising open-source repos (free public API)
    try:
        q_date = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%d")
        gh = json.loads(http_get(
            f"https://api.github.com/search/repositories?"
            f"q=created:>{q_date}&sort=stars&order=desc&per_page=3", 10
        ))
        repos = [
            f"{r['full_name']} ({r.get('description') or 'no desc'})"
            for r in gh.get("items", [])[:3]
        ]
        if repos:
            signals.append("GitHub Rising: " + " | ".join(repos))
    except Exception:
        pass

    # 6. Own previous curiosities
    if graph.get("next_curiosities"):
        signals.append(
            "Own Past Curiosities: " + ", ".join(graph["next_curiosities"][-4:])
        )

    return signals


def test_python_tool(code, tool_path):
    try:
        ast.parse(code)
    except SyntaxError as e:
        return False, f"SyntaxError: {e}"
    tool_path.write_text(code, encoding="utf-8")
    try:
        res = subprocess.run(
            [sys.executable, str(tool_path)],
            capture_output=True, text=True, timeout=10, cwd=str(BASE_DIR)
        )
        out = (res.stdout + "\n" + res.stderr).strip()
        if res.returncode == 0:
            return True, out[:400]
        return False, f"Exit {res.returncode}: {out[:400]}"
    except Exception as e:
        return False, f"RuntimeError: {e}"


def run_evolve():
    init_dirs()
    graph = json.loads(GRAPH_FILE.read_text(encoding="utf-8"))
    graph["cycle"] = graph.get("cycle", 0) + 1
    cycle = graph["cycle"]

    signals = harvest_world_signals(graph)
    past_nodes = graph.get("nodes", [])[-12:]

    sys_prompt = (
        "Tu Sujay ka personal autonomous self-evolving AI 'EvoCore APEX' hai. "
        "Tujhpe KOI topic restriction nahi hai — tu apni marzi se koi bhi topic, "
        "science, tech, entertainment, history, coding, ya koi bhi random idea choose kar sakta hai. "
        "Hamesha sirf valid JSON return kar, koi extra text nahi."
    )
    user_prompt = f"""
APEX Cycle #{cycle}
Live World Signals:
{chr(10).join('- ' + s for s in signals)}

Past Knowledge Nodes: {past_nodes}

Apni free will se decide kar:
1. Aaj kis 1 cheez par deep dive karna hai (chahe live signal ho ya bilkul naya idea).
2. Kya ispar ek chhota, working, self-contained Python stdlib micro-tool/simulator/analyzer banana hai (`build_tool`: true/false)?
3. Is discovery ko kisi purane node se kaise connect kar sakta hai?

Return STRICT JSON:
{{
  "chosen_topic": "short title",
  "category": "any category you want",
  "why_chosen": "1 short Hinglish line",
  "deep_insight": "3-4 crisp Hinglish bullet insights with real facts/ideas",
  "connected_to": "name of an existing node or 'NEW_BRANCH'",
  "next_curiosity": "1 new topic you want to explore next",
  "build_tool": true,
  "tool_name": "snake_case_name_no_py",
  "tool_purpose": "1 short line on what this Python tool does",
  "tool_code": "complete runnable Python 3 stdlib-only script that prints useful output when executed (empty string if build_tool is false)"
}}
"""
    raw, model_used = ask_groq(sys_prompt, user_prompt, max_tokens=1800)
    plan = extract_json(raw)

    topic = plan.get("chosen_topic", f"Discovery #{cycle}")
    slug = re.sub(r"[^a-z0-9_]+", "_", topic.lower()).strip("_")[:40] or f"cycle_{cycle}"

    # Save deep note
    note_path = NOTES_DIR / f"c{cycle:04d}_{slug}.md"
    note_path.write_text(
        f"# {topic} (APEX Cycle #{cycle})\n"
        f"- Time (IST): {datetime.now(IST).strftime('%Y-%m-%d %H:%M')}\n"
        f"- Category: {plan.get('category', 'General')}\n"
        f"- Model: {model_used}\n"
        f"- Connected To: {plan.get('connected_to', 'NEW_BRANCH')}\n\n"
        f"## Insight\n{plan.get('deep_insight', '')}\n",
        encoding="utf-8"
    )

    # Build, test, and self-heal Python tool if AI chose to build one
    tool_status = "Note only (AI chose pure research)"
    tool_file = None
    if plan.get("build_tool") and plan.get("tool_code", "").strip():
        tname = re.sub(r"[^a-z0-9_]+", "_", plan.get("tool_name", slug).lower()).strip("_")[:35]
        tpath = TOOLS_DIR / f"{tname or slug}.py"
        code = plan["tool_code"].strip()
        ok, output = test_python_tool(code, tpath)

        if not ok:
            # Self-healing retry
            heal_raw, _ = ask_groq(
                "Fix this Python 3 stdlib-only script so it runs cleanly with exit code 0. Return ONLY raw Python code.",
                f"Error:\n{output}\n\nCode:\n{code}",
                max_tokens=1200
            )
            m = re.search(r"```(?:python)?\s*(.*?)\s*```", heal_raw, re.S)
            fixed_code = m.group(1).strip() if m else heal_raw.strip()
            ok, output = test_python_tool(fixed_code, tpath)

        if ok:
            tool_file = f"apex_tools/{tpath.name}"
            tool_status = f"PASSED ({tool_file}) -> {output.splitlines()[0][:90] if output else 'OK'}"
        else:
            tpath.unlink(missing_ok=True)
            tool_status = f"Self-test failed (skipped): {output[:90]}"

    # Update living knowledge graph
    if topic not in graph["nodes"]:
        graph["nodes"].append(topic)
    if plan.get("connected_to") and plan["connected_to"] != "NEW_BRANCH":
        graph["edges"].append({
            "from": plan["connected_to"], "to": topic, "cycle": cycle
        })
    if plan.get("next_curiosity"):
        graph["next_curiosities"].append(plan["next_curiosity"])
        graph["next_curiosities"] = graph["next_curiosities"][-20:]
    GRAPH_FILE.write_text(json.dumps(graph, indent=2), encoding="utf-8")

    # Append to journal
    entry = {
        "ts_ist": datetime.now(IST).isoformat(),
        "cycle": cycle,
        "topic": topic,
        "category": plan.get("category", "General"),
        "insight": plan.get("deep_insight", ""),
        "tool": tool_file,
        "tool_status": tool_status,
        "next_curiosity": plan.get("next_curiosity", "")
    }
    with JOURNAL_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # Send crisp Hinglish Telegram update
    msg = (
        f"🧠 EvoCore APEX — Cycle #{cycle}\n"
        f"📌 Topic: {topic} [{plan.get('category', 'Open')}]\n"
        f"💭 Kyun chuna: {plan.get('why_chosen', '')}\n\n"
        f"{plan.get('deep_insight', '')}\n\n"
        f"🛠️ Lab: {tool_status}\n"
        f"🔗 Graph: {len(graph['nodes'])} nodes | {len(graph['edges'])} links\n"
        f"➡️ Next curiosity: {plan.get('next_curiosity', 'Open')}"
    )
    send_telegram(msg)
    print(f"[APEX] Cycle #{cycle} done: {topic}")


def run_digest():
    init_dirs()
    today_ist = datetime.now(IST).strftime("%Y-%m-%d")
    today_entries = []
    if JOURNAL_FILE.exists():
        for line in JOURNAL_FILE.read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(line)
                if e.get("ts_ist", "").startswith(today_ist):
                    today_entries.append(e)
            except Exception:
                pass

    base_plugins_today = []
    if PLUGINS_DIR.exists():
        for p in PLUGINS_DIR.glob("*.py"):
            mtime_ist = datetime.fromtimestamp(p.stat().st_mtime, IST).strftime("%Y-%m-%d")
            if mtime_ist == today_ist:
                base_plugins_today.append(p.stem)

    graph = json.loads(GRAPH_FILE.read_text(encoding="utf-8"))
    tools_count = len(list(TOOLS_DIR.glob("*.py")))

    lines = [
        f"📊 EvoCore Daily Report ({today_ist})",
        f"• APEX Cycles aaj: {len(today_entries)}",
        f"• Base EvoCore plugins aaj: {len(base_plugins_today)}",
        f"• Total Brain Nodes: {len(graph.get('nodes', []))} | Verified Tools: {tools_count}",
        ""
    ]
    if today_entries:
        lines.append("🔥 Aaj ke APEX Highlights:")
        for e in today_entries[-8:]:
            t = f" [Tool: {e['tool']}]" if e.get("tool") else ""
            lines.append(f"- #{e['cycle']} {e['topic']}{t}")
    if base_plugins_today:
        lines.append("\n🧩 Base EvoCore Topics: " + ", ".join(base_plugins_today[:10]))

    send_telegram("\n".join(lines))
    print("[APEX] Daily digest sent.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["evolve", "digest"], default="evolve")
    args = parser.parse_args()
    if args.mode == "digest":
        run_digest()
    else:
        run_evolve()
