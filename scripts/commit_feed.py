"""Generate the Wired commit feed from explicitly listed public projects."""
import json
import urllib.request
from pathlib import Path
from html import escape

OWNER = "1nunt"
REPOS = ["LainOS-Windows", "roxy-soulseek", "cleandiscord", "1nunt-site"]
def get(path):
    req = urllib.request.Request("https://api.github.com/" + path, headers={"Accept": "application/vnd.github+json", "User-Agent": "wired-profile-feed"})
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.load(response)

rows = []
for repo in REPOS:
    info = get(f"repos/{OWNER}/{repo}")
    if info.get("private") or info.get("visibility") != "public":
        continue
    for item in get(f"repos/{OWNER}/{repo}/commits?author={OWNER}&per_page=5"):
        if (item.get("author") or {}).get("login", "").lower() != OWNER.lower():
            continue
        c = item["commit"]
        rows.append((c["author"]["date"], repo, item["sha"][:7], c["message"].splitlines()[0]))
rows.sort(reverse=True)
rows = rows[:5]
height = max(105, 47 + len(rows) * 48 + 12)
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}">',
f'<rect x="1" y="1" width="898" height="{height-2}" rx="5" fill="#101612" stroke="#43564a"/>',
'<path d="M1 32H899" stroke="#35473b"/><g font-family="monospace">',
'<text x="18" y="21" fill="#9ab99e" font-size="12">LAYER 04 // COMMIT TRANSMISSIONS</text>',
'<text x="882" y="21" text-anchor="end" fill="#839989" font-size="10">PUBLIC PROJECTS / 1NUNT</text>']
if rows:
    parts.append(f'<path d="M23 48V{height-24}" stroke="#43564a"/>')
for i, (date, repo, sha, message) in enumerate(rows):
    y = 61 + i * 48
    message = "".join(c for c in message if ord(c) >= 32)
    message = message if len(message) <= 88 else message[:85] + "..."
    parts.extend([f'<circle cx="23" cy="{y}" r="4" fill="#a6bca5"/>',
        f'<text x="40" y="{y}" fill="#d7e2d2" font-size="14">{escape(message)}</text>',
        f'<text x="40" y="{y+19}" fill="#839989" font-size="11">{escape(repo)} / {sha} / {date[:10]}</text>'])
if not rows:
    parts.append('<text x="18" y="70" fill="#839989" font-size="14">No matching public commits found.</text>')
parts.append('</g></svg>')
Path("assets/commit-feed.svg").write_text("\n".join(parts)+"\n", encoding="utf-8")
