import json, os, re, urllib.request
from collections import Counter

USER = os.getenv("GH_USER", "SahinShazi")
TOKEN = os.getenv("GITHUB_TOKEN")

def api(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)

repos, page = [], 1
while True:
    batch = api(f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}")
    repos += batch
    if len(batch) < 100:
        break
    page += 1
repos = [r for r in repos if not r["fork"] and not r["private"] and r["name"].lower() != USER.lower()]

langs = Counter()
for r in repos:
    langs.update(api(r["languages_url"]))
total = sum(langs.values()) or 1
top = langs.most_common(8)

def cell(text):
    text = " ".join((text or "—").split()).replace("|", "/").replace("<", "&lt;")
    return text[:80] + ("…" if len(text) > 80 else "")

def table(items):
    rows = ["| Project | About | Language | ⭐ | Updated |", "|---|---|---|---|---|"]
    for r in items:
        rows.append(f"| [**{r['name']}**]({r['html_url']}) | {cell(r['description'])} | "
                    f"{r['language'] or '—'} | {r['stargazers_count']} | {r['pushed_at'][:10]} |")
    return "\n".join(rows)

ICONS = {"JavaScript": "js", "TypeScript": "ts", "HTML": "html", "CSS": "css", "Python": "py",
         "Java": "java", "Kotlin": "kotlin", "C": "c", "C++": "cpp", "Shell": "bash", "PHP": "php",
         "Dart": "dart", "Go": "go", "Rust": "rust"}
icons = ",".join(ICONS[n] for n, _ in langs.most_common() if n in ICONS)

bars = "\n".join(
    f"{n[:12]:<12} {'█' * round(b / total * 25):░<25} {b / total * 100:5.1f}%" for n, b in top)

sections = {
    "SUMMARY": f"**{len(repos)}** public projects · **{sum(r['stargazers_count'] for r in repos)}** stars · "
               f"**{len(langs)}** languages",
    "LATEST": table(sorted(repos, key=lambda r: r["pushed_at"], reverse=True)[:6]),
    "TOP": table(sorted(repos, key=lambda r: (r["stargazers_count"], r["pushed_at"]), reverse=True)[:6]),
    "STACK": f'<p align="center"><img src="https://skillicons.dev/icons?i={icons},git,github,vscode" alt="Tech stack" /></p>',
    "LANGS": f"```text\n{bars}\n```",
}

with open("README.md", encoding="utf-8") as f:
    readme = f.read()
for key, body in sections.items():
    start, end = f"<!--START:{key}-->", f"<!--END:{key}-->"
    readme, n = re.subn(f"{start}.*?{end}", lambda _: f"{start}\n{body}\n{end}", readme, flags=re.S)
    if not n:
        print(f"warning: marker {key} not found")
with open("README.md", "w", encoding="utf-8") as f:
    f.write(readme)
