import urllib.request
import urllib.parse
import json
import re
from html.parser import HTMLParser
import memory

HEADERS = {"User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 EvoCore/1.0"}

class CleanTextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = False
        self.chunks = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg", "footer", "nav"):
            self.skip = True

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg", "footer", "nav"):
            self.skip = False

    def handle_data(self, data):
        if not self.skip:
            t = data.strip()
            if len(t) > 2:
                self.chunks.append(t)

def clean_url(url):
    m = re.search(r"https?://[^\s\)\]\>\"']+", url)
    return m.group(0) if m else url.strip()

def learn_from_url(topic, url):
    url = clean_url(url)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw_html = resp.read().decode("utf-8", errors="ignore")
    p = CleanTextParser()
    p.feed(raw_html)
    clean = re.sub(r"\s+", " ", " ".join(p.chunks))[:3500]
    memory.save_knowledge(topic, url, clean)
    return clean[:250]

def search_duckduckgo(query, limit=3):
    url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    links = re.findall(r'class="result__a"[^>]+href="([^"]+)"', html)
    urls = []
    for lk in links:
        if "uddg=" in lk:
            real = urllib.parse.unquote(lk.split("uddg=")[1].split("&")[0])
        else:
            real = lk
        if real.startswith("http") and real not in urls:
            urls.append(real)
        if len(urls) >= limit:
            break
    return urls

def auto_research(query, limit=2):
    urls = []
    try:
        urls = search_duckduckgo(query, limit=limit)
    except Exception:
        pass
    if not urls:
        api = f"https://en.wikipedia.org/w/api.php?action=opensearch&search={urllib.parse.quote(query)}&limit={limit}&format=json"
        req = urllib.request.Request(api, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=12) as resp:
            urls = json.loads(resp.read().decode("utf-8"))[3]
    learned = []
    for u in urls:
        try:
            prev = learn_from_url(query, u)
            learned.append((u.split("/")[-1][:40] or query, u, prev[:140]))
        except Exception as e:
            learned.append((query, u, f"Skip: {e}"))
    return learned
