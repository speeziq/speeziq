import json, os, urllib.request
from xml.sax.saxutils import escape
USER = "speeziq"

def get(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={"User-Agent": USER})
    if os.getenv("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

user = get(f"/users/{USER}")
repos, page = [], 1
while True:
    batch = get(f"/users/{USER}/repos?per_page=100&page={page}")
    repos += batch
    if len(batch) < 100:
        break
    page += 1
own = [r for r in repos if not r["fork"]]
langs = {}
for r in own:
    for k, v in get(f"/repos/{USER}/{r['name']}/languages").items():
        langs[k] = langs.get(k, 0) + v
total = sum(langs.values()) or 1
top = sorted(langs.items(), key=lambda x: -x[1])[:5]

def t(x, y, s, size=16, color="#fff", anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="700" fill="{color}" text-anchor="{anchor}">{escape(str(s))}</text>'

box = 'rx="18" fill="#050D26" stroke="#1B2A5E"'
out = ""
nums = [("Repositories", user["public_repos"]), ("Stars", sum(r["stargazers_count"] for r in own)),
        ("Followers", user["followers"]), ("Following", user["following"])]
for i, (name, value) in enumerate(nums):
    x, y = (i % 2) * 248, (i // 2) * 116
    out += f'<rect x="{x+1}" y="{y+1}" width="234" height="102" {box}/>' + t(x+118, y+54, value, 34, anchor="middle") + t(x+118, y+82, name, 15, "#9aa0b4", "middle")
out += f'<rect x="497" y="1" width="502" height="218" {box}/>' + t(521, 36, "Top Languages", 20)
for i, (name, v) in enumerate(top):
    y = 66 + i * 32
    pct = v / total * 100
    out += t(521, y, name, 14) + f'<rect x="650" y="{y-10}" width="260" height="9" rx="4" fill="#14245A"/><rect x="650" y="{y-10}" width="{max(pct*2.6,4):.0f}" height="9" rx="4" fill="#fff"/>' + t(975, y, f"{pct:.0f}%", 13, "#9aa0b4", "end")
if not top:
    out += t(521, 80, "No public code yet", 15, "#9aa0b4")
os.makedirs("assets", exist_ok=True)
with open("assets/stats.svg", "w") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 220" width="1000" height="220" font-family="Segoe UI,Helvetica,Arial,sans-serif">{out}</svg>')
