import html
import json
import os
import re
import textwrap
import urllib.request
from collections import Counter

USER = os.getenv("GH_USER", "SahinShazi")
TOKEN = os.getenv("GITHUB_TOKEN")
CARDS_DIR = "cards"
FONT_STACK = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans Bengali','Hind Siliguri',Helvetica,Arial,sans-serif"

LANG_COLORS = {
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Python": "#3572A5",
    "Java": "#b07219",
    "Kotlin": "#A97BFF",
    "C": "#555555",
    "C++": "#f34b7d",
    "Shell": "#89e051",
    "PHP": "#4F5D95",
    "Dart": "#00B4AB",
    "Go": "#00ADD8",
    "Rust": "#dea584",
    "PLpgSQL": "#336790",
}

def api(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)

def esc(text):
    return html.escape(str(text), quote=True)

def safe_slug(name):
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-.")
    return slug or "repo"

def clip(text, limit):
    text = " ".join((text or "—").split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"

def wrap_lines(text, width, max_lines=2):
    text = " ".join((text or "—").split())
    lines = textwrap.wrap(text, width=width, break_long_words=True, break_on_hyphens=True)
    if not lines:
        return ["—"]
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][: max(1, width - 1)].rstrip() + "…"
    return lines

def make_header_desktop_svg():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="40" viewBox="0 0 880 40" role="img" aria-label="Project table header">
  <rect x="0.5" y="0.5" width="879" height="39" rx="6" fill="#161b22" stroke="#30363d"/>
  <text x="16" y="25" font-family="{FONT_STACK}" font-size="12" font-weight="600" fill="#8b949e">Project</text>
  <text x="236" y="25" font-family="{FONT_STACK}" font-size="12" font-weight="600" fill="#8b949e">About</text>
  <text x="616" y="25" font-family="{FONT_STACK}" font-size="12" font-weight="600" fill="#8b949e">Language</text>
  <text x="726" y="25" font-family="{FONT_STACK}" font-size="12" font-weight="600" fill="#8b949e">Stars</text>
  <text x="786" y="25" font-family="{FONT_STACK}" font-size="12" font-weight="600" fill="#8b949e">Updated</text>
</svg>
'''

def make_header_mobile_svg():
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1" viewBox="0 0 1000 1" aria-hidden="true"></svg>\n'

def make_row_svg(r):
    name = esc(clip(r["name"], 26))
    about = esc(clip(r.get("description"), 54))
    lang_raw = r.get("language") or "—"
    lang = esc(clip(lang_raw, 12))
    color = LANG_COLORS.get(lang_raw, "#8b949e")
    stars = esc(r["stargazers_count"])
    updated = esc(r["pushed_at"][:10])
    dot = f'<circle cx="621" cy="26" r="5" fill="{color}"/>' if lang_raw != "—" else ""
    lang_x = 632 if lang_raw != "—" else 616

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="52" viewBox="0 0 880 52" role="img" aria-label="{name}">
  <rect x="0.5" y="0.5" width="879" height="51" rx="6" fill="#0d1117" stroke="#30363d"/>
  <text x="16" y="31" font-family="{FONT_STACK}" font-size="14" font-weight="600" fill="#58a6ff">{name}</text>
  <text x="236" y="31" font-family="{FONT_STACK}" font-size="13" fill="#c9d1d9">{about}</text>
  {dot}
  <text x="{lang_x}" y="31" font-family="{FONT_STACK}" font-size="13" fill="#c9d1d9">{lang}</text>
  <text x="726" y="31" font-family="{FONT_STACK}" font-size="13" fill="#e3b341">★ {stars}</text>
  <text x="786" y="31" font-family="{FONT_STACK}" font-size="12" fill="#8b949e">{updated}</text>
</svg>
'''

def make_mobile_card_svg(r):
    name = esc(clip(r["name"], 32))
    desc_lines = wrap_lines(r.get("description"), width=42, max_lines=2)
    lang_raw = r.get("language") or "—"
    lang = esc(clip(lang_raw, 14))
    color = LANG_COLORS.get(lang_raw, "#8b949e")
    stars = esc(r["stargazers_count"])
    updated = esc(r["pushed_at"][:10])

    line1 = esc(desc_lines[0])
    line2 = esc(desc_lines[1]) if len(desc_lines) > 1 else ""
    line2_el = (
        f'<text x="16" y="70" font-family="{FONT_STACK}" font-size="12.5" fill="#c9d1d9">{line2}</text>'
        if line2
        else ""
    )
    meta_y = 96 if line2 else 82
    height = 114 if line2 else 100
    dot = f'<circle cx="21" cy="{meta_y - 4}" r="5" fill="{color}"/>' if lang_raw != "—" else ""
    lang_x = 32 if lang_raw != "—" else 16

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="{height}" viewBox="0 0 360 {height}" role="img" aria-label="{name}">
  <rect x="0.5" y="0.5" width="359" height="{height - 1}" rx="10" fill="#0d1117" stroke="#30363d"/>
  <text x="16" y="28" font-family="{FONT_STACK}" font-size="15" font-weight="600" fill="#58a6ff">{name}</text>
  <text x="16" y="51" font-family="{FONT_STACK}" font-size="12.5" fill="#c9d1d9">{line1}</text>
  {line2_el}
  {dot}
  <text x="{lang_x}" y="{meta_y}" font-family="{FONT_STACK}" font-size="12" fill="#8b949e">{lang}</text>
  <text x="148" y="{meta_y}" font-family="{FONT_STACK}" font-size="12" fill="#e3b341">★ {stars}</text>
  <text x="344" y="{meta_y}" text-anchor="end" font-family="{FONT_STACK}" font-size="12" fill="#8b949e">{updated}</text>
</svg>
'''

def write_file(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

def render_responsive_list(items):
    lines = [
        '<picture><source media="(max-width: 767px)" srcset="cards/header-mobile.svg"><img src="cards/header.svg" width="100%" alt=""></picture>'
    ]
    for r in items:
        slug = safe_slug(r["name"])
        url = esc(r["html_url"])
        alt = esc(r["name"])
        lines.append(
            f'<a href="{url}"><picture>'
            f'<source media="(max-width: 767px)" srcset="cards/{slug}-mobile.svg">'
            f'<img src="cards/{slug}-row.svg" width="100%" alt="{alt}">'
            f'</picture></a>'
        )
    return "\n<br>\n".join(lines)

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
top_langs = langs.most_common(8)

latest_items = sorted(repos, key=lambda r: r["pushed_at"], reverse=True)[:6]
top_items = sorted(repos, key=lambda r: (r["stargazers_count"], r["pushed_at"]), reverse=True)[:6]

os.makedirs(CARDS_DIR, exist_ok=True)
keep = {"header.svg", "header-mobile.svg"}
write_file(os.path.join(CARDS_DIR, "header.svg"), make_header_desktop_svg())
write_file(os.path.join(CARDS_DIR, "header-mobile.svg"), make_header_mobile_svg())

seen = set()
for r in latest_items + top_items:
    slug = safe_slug(r["name"])
    if slug in seen:
        continue
    seen.add(slug)
    row_file = f"{slug}-row.svg"
    mob_file = f"{slug}-mobile.svg"
    keep.add(row_file)
    keep.add(mob_file)
    write_file(os.path.join(CARDS_DIR, row_file), make_row_svg(r))
    write_file(os.path.join(CARDS_DIR, mob_file), make_mobile_card_svg(r))

for existing in os.listdir(CARDS_DIR):
    full = os.path.join(CARDS_DIR, existing)
    if existing not in keep and os.path.isfile(full):
        os.remove(full)

ICONS = {
    "JavaScript": "js", "TypeScript": "ts", "HTML": "html", "CSS": "css", "Python": "py",
    "Java": "java", "Kotlin": "kotlin", "C": "c", "C++": "cpp", "Shell": "bash", "PHP": "php",
    "Dart": "dart", "Go": "go", "Rust": "rust",
}
icons = ",".join(ICONS[n] for n, _ in langs.most_common() if n in ICONS)

bars = "\n".join(
    f"{n[:12]:<12} {'█' * round(b / total * 25):░<25} {b / total * 100:5.1f}%" for n, b in top_langs
)

sections = {
    "SUMMARY": f"**{len(repos)}** public projects · **{sum(r['stargazers_count'] for r in repos)}** stars · "
               f"**{len(langs)}** languages",
    "LATEST": render_responsive_list(latest_items),
    "TOP": render_responsive_list(top_items),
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
