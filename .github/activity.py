import json
from html import escape
import os
import re
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

user = "Tejaswini-Gujjeti"


def fetch(url):
    headers = {"User-Agent": "profile-calendar"}
    if os.getenv("GH_TOKEN") and url.startswith("https://api.github.com/"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return response.read().decode()


html = fetch(f"https://github.com/users/{user}/contributions")
days = sorted(re.findall(r'data-date="([\d-]+)"[^>]*data-level="(\d)"[^>]*>.*?<tool-tip[^>]*>(No|[\d,]+) contributions? on', html, re.S))
assert 365 <= len(days) <= 371, "Unexpected GitHub calendar"
counts = [int(n.replace(",", "")) if n != "No" else 0 for _, _, n in days]
run = best = 0
for count in counts:
    run = run + 1 if count else 0
    best = max(best, run)

repos = json.loads(fetch(f"https://api.github.com/users/{user}/repos?per_page=100"))
languages = Counter(r["language"] for r in repos if r["language"] and not r["fork"])
colors = ["#2b3457", "#A855F7", "#6366F1", "#399de8", "#22D3EE"]
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="548" viewBox="0 0 1000 548" font-family="Verdana,sans-serif" fill="#edf6ff">',
       '<rect width="1000" height="548" rx="20" fill="#0D1117"/>']


def label(x, y, value, size=21, color="#edf6ff"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{value}</text>')


for i, (key, value) in enumerate([("Contributions", sum(counts)), ("Streak (days)", run),
                                  ("Best streak", best), ("Public repos", len(repos)),
                                  ("Stars", sum(r["stargazers_count"] for r in repos))]):
    label(35+i*196, 43, key, 20, "#b5c4ff")
    label(35+i*196, 89, value, 36)

label(35, 139, "Weekly activity")
label(345, 139, days[0][0] + "   /   " + days[-1][0], 18, "#b5c4ff")
weeks = [sum(counts[i:i+7]) for i in range(0, len(days), 7)]
points = " ".join(f"{52+i*17},{232-72*v/max(1,max(weeks)):.1f}" for i, v in enumerate(weeks))
svg.append(f'<polyline points="{points}" fill="none" stroke="#52daff" stroke-width="4" stroke-linejoin="round"/>')
for i, (_, level, _) in enumerate(days):
    week, day = divmod(i, 7)
    x, y = 100 + week*16 - day*9, 302 + day*14 - week*0.45
    h = 3 + int(level)*11
    svg.append(f'<g transform="translate({x} {y-h})" fill="{colors[int(level)]}">'
               f'<path d="M-8 10l15 3v{h}l-15 -3Z" opacity=".72"/>'
               f'<path d="M15 3l-8 10v{h}l8 -10Z" opacity=".45"/>'
               '<path d="M0 0l15 3 -8 10 -15 -3Z"/>')
    if int(level):
        svg.append(f'<animate attributeName="opacity" values="1;.48;1" begin="{week*.08:.2f}s" dur="6s" repeatCount="indefinite"/>')
    svg.append("</g>")
label(35, 471, "Primary languages by public repository count (excluding forks)", 19, "#b5c4ff")
for i, (lang, n) in enumerate(languages.most_common(4)):
    label(35+i*240, 514, f"{escape(lang)}  {n}", 21, colors[4-i//2])
Path("assets/activity.svg").write_text("\n".join(svg) + "\n</svg>\n", encoding="utf-8")
