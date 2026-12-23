#!/usr/bin/env python3
"""Draws the profile page: animated SVG cards made of contribution squares.

Runs daily in GitHub Actions. Without a token it still draws everything,
and the activity cards say they are waiting for the first run.
"""
import base64
import datetime as dt
import json
import os
import urllib.request
from html import escape

USER = "digital-builds-in"
TOKEN = os.environ.get("GITHUB_TOKEN")

THEMES = {
    "dark": dict(card="#132019", line="#2a3d30", ink="#f6f0e1", dim="#a9b5a6",
                 levels=["#1e2f24", "#4a3437", "#7d4a50", "#b9686f", "#ec9ea0"],
                 langs=["#ec9ea0", "#8fae72", "#f6f0e1", "#b08a8d"]),
    "light": dict(card="#fdf9ee", line="#e8dfca", ink="#233f2b", dim="#5b665a",
                  levels=["#f0e9d8", "#f2cfc9", "#e8a19f", "#c96a70", "#98454e"],
                  langs=["#c96a70", "#233f2b", "#7d9460", "#a07578"]),
}

# repo, title, two lines of description, stack, first published
PROJECTS = [
    ("Bouquet", "Bouquet", ["An interactive 3D bouquet with", "a private, encrypted message."], "Three.js, JavaScript", "2026-12"),
    ("Reaction-Garden", "Reaction Garden", ["Class 12 named reactions,", "explained and practised."], "HTML, CSS, JavaScript", "2026-11"),
    ("The-Quantum-zoo", "The Quantum Zoo", ["The 17 fundamental particles", "in plain words."], "HTML, JavaScript", "2026-10"),
    ("Almanac", "Almanac", ["Searchable stories of", "notable people."], "JavaScript, Wikipedia data", "2026-10"),
    ("Degree-Roadmap-India", "Degree Roadmap", ["Degree pathways in India after", "Class 12 and graduation."], "HTML, CSS, JavaScript", "2026-10"),
    ("Sangam-premium-webpage", "Sangam Accounting", ["Contact page for an accounting", "and tax service."], "HTML, CSS", "2026-10"),
    ("Rohit-Resume", "Accounting Resume", ["A one page web resume."], "HTML, CSS, JavaScript", "2026-10"),
]

# Squares build in, stay for most of the loop, then clear and rebuild.
CSS = """text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.s{animation:b 18s ease-out infinite both}
@keyframes b{0%{opacity:0}4%{opacity:1}92%{opacity:1}96%,100%{opacity:0}}
@media (prefers-reduced-motion:reduce){.s{animation:none}}"""


def sq(x, y, size, fill, delay=None):
    anim = "" if delay is None else f' class="s" style="animation-delay:{delay:.2f}s"'
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="{size * .18:.1f}" fill="{fill}"{anim}/>'


def text(x, y, s, fill, size=14, weight=400, anchor="start"):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'


def card(w, h, body, t, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">'
            f'<style>{CSS}</style><rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["card"]}" stroke="{t["line"]}"/>{body}</svg>')


def heading(t, name, command):
    return sq(24, 22, 12, t["levels"][4]) + text(44, 33, name, t["ink"], 16, 700) + text(54 + len(name) * 10, 33, command, t["dim"], 13)


def hero(t):
    """The logo on its cream ground, with its pink squares building at the sides."""
    logo = base64.b64encode(open("logo.jpg", "rb").read()).decode()
    body = [f'<rect x="1" y="1" width="838" height="398" rx="9" fill="#fdf9ee"/>',
            f'<image x="150" y="4" width="540" height="392" href="data:image/jpeg;base64,{logo}"/>']
    shades = ["#e8a19f", "#c96a70", "#a9777a", "#f2cfc9"]
    spots = [(0, 1), (1, 0), (1, 2), (2, 1), (3, 3), (0, 4), (2, 5)]
    for i, (c, r) in enumerate(spots):
        size = 18 if i % 2 else 13
        body.append(sq(34 + c * 27, 36 + r * 27, size, shades[i % 4], i * .18))
        body.append(sq(806 - size - c * 27, 364 - size - r * 27, size, shades[(i + 1) % 4], i * .18))
    return card(840, 400, "".join(body), t, "Digital Builds: ideas, code, real solutions")


def log(t):
    body = [heading(t, "log", "git log --graph")]
    rows = PROJECTS[:6]
    body.append(f'<path d="M30 66V{66 + 30 * (len(rows) - 1)}" stroke="{t["levels"][2]}" stroke-width="2"/>')
    for i, (_, title, desc, _, month) in enumerate(rows):
        y = 66 + i * 30
        when = dt.datetime.strptime(month, "%Y-%m").strftime("%b %Y")
        body.append(sq(24, y - 6, 12, t["levels"][4], i * .15))
        body.append(text(50, y + 5, title, t["ink"], 14, 700))
        body.append(text(230, y + 5, " ".join(desc), t["dim"], 13))
        body.append(text(816, y + 5, when, t["dim"], 12, anchor="end"))
    return card(840, 240, "".join(body), t, "Projects published: " + ", ".join(p[1] for p in rows))


def stack(t):
    body = [heading(t, "stack", "ls ~/stack")]
    names = ["HTML", "CSS", "JavaScript", "Three.js", "SVG", "Python"]
    for i, n in enumerate(names):
        x = 24 + i * 134
        for k in range(9):
            body.append(sq(x + 37 + (k % 3) * 14, 56 + (k // 3) * 14, 12, t["levels"][1 + (k + i) % 4], i * .1 + k * .03))
        body.append(text(x + 57, 122, n, t["ink"], 13, 700, "middle"))
    return card(840, 142, "".join(body), t, "Tools: " + ", ".join(names))


def stats(t, data):
    body = [heading(t, "stats", "gh repo list")]
    days = data.get("days") or []
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    numbers = [(len(PROJECTS), "projects"),
               (data.get("total", "-"), "contributions this year"),
               (best if days else "-", "longest streak, days")]
    for i, (value, label) in enumerate(numbers):
        y = 82 + i * 48
        body.append(text(24, y, value, t["levels"][4], 30, 700))
        body.append(text(120, y - 4, label, t["dim"], 13))
    langs = data["languages"]
    total = sum(v for _, v in langs) or 1
    cells = []
    for i, (_, v) in enumerate(langs):
        cells += [i] * round(v / total * 100)
    cells = (cells + [0] * 100)[:100]
    for k, i in enumerate(cells):
        body.append(sq(440 + (k % 10) * 14, 56 + (k // 10) * 14, 12, t["langs"][i], k * .012))
    for i, (name, v) in enumerate(langs):
        y = 72 + i * 26
        body.append(sq(604, y - 10, 11, t["langs"][i]))
        body.append(text(624, y, name, t["ink"], 13))
        body.append(text(816, y, f"{v / total:.0%}", t["dim"], 13, anchor="end"))
    return card(840, 214, "".join(body), t, "Project count, activity and languages used")


def activity(t, data):
    body = [heading(t, "activity", "last 12 months")]
    days = data.get("days")
    top = max((n for _, n in days), default=0) if days else 0
    offset = (dt.date.fromisoformat(days[0][0]).weekday() + 1) % 7 if days else 0
    for k in range(offset, offset + len(days) if days else 371):
        n = days[k - offset][1] if days else 0
        level = 0 if not n else min(4, 1 + int(n / top * 3.99))
        x, y = 24 + (k // 7) * 15, 52 + (k % 7) * 15
        body.append(sq(x, y, 12, t["levels"][level], (k // 7) * .03 if level else None))
    note = f'{data["total"]} contributions' if days else "Fills with real activity on the first workflow run"
    body.append(text(816, 178, note, t["dim"], 12, anchor="end"))
    return card(840, 192, "".join(body), t, note)


def project(t, p, i):
    _, title, desc, tools, _ = p
    body = [sq(20, 22, 12, t["levels"][4]), text(40, 33, title, t["ink"], 16, 700)]
    for j, line in enumerate(desc):
        body.append(text(20, 62 + j * 20, line, t["dim"], 13))
    body.append(text(20, 124, tools, t["ink"], 12))
    for k in range(6):
        body.append(sq(344 + (k % 3) * 14, 20 + (k // 3) * 14, 11, t["levels"][1 + (k * 3 + i) % 4], k * .08 + i * .1))
    return card(406, 142, "".join(body), t, f"{title}: {' '.join(desc)}")


def request(url, payload=None):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    body = json.dumps(payload).encode() if payload else None
    with urllib.request.urlopen(urllib.request.Request(url, body, headers), timeout=30) as r:
        return json.load(r)


def fetch():
    """Real numbers from GitHub. A failed request raises, so old cards are kept."""
    sizes = {}
    for p in PROJECTS:
        for name, n in request(f"https://api.github.com/repos/{USER}/{p[0]}/languages").items():
            sizes[name] = sizes.get(name, 0) + n
    q = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"
    cal = request("https://api.github.com/graphql", {"query": q, "variables": {"u": USER}})["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    return {"languages": sorted(sizes.items(), key=lambda kv: -kv[1])[:4], "total": cal["totalContributions"], "days": days}


def picture(name, alt, width="100%"):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<img alt="{escape(alt)}" src="assets/{name}-light.svg" width="{width}"></picture>')


def readme():
    out = ['<div align="center">', "", picture("hero", "Digital Builds: ideas, code, real solutions"), "",
           picture("log", "Project history"), "", picture("stack", "HTML, CSS, JavaScript, Three.js, SVG and Python"), "",
           picture("stats", "Projects, activity and languages"), "", picture("activity", "Contribution activity"), "", "## Projects", ""]
    for i, p in enumerate(PROJECTS):
        out.append(f'<a href="https://{USER}.github.io/{p[0]}/">{picture(f"project-{i}", p[1] + ": " + " ".join(p[2]), "49%")}</a>')
    links = " · ".join(f"[{p[1]}](https://github.com/{USER}/{p[0]})" for p in PROJECTS)
    out += ["", "Select a card to open the live site.", "", f"**Source code:** {links}", "", "</div>", ""]
    return "\n".join(out)


def main():
    if TOKEN:
        data = fetch()
    else:
        data = json.load(open("seed.json"))
    os.makedirs("assets", exist_ok=True)
    for mode, t in THEMES.items():
        cards = {"hero": hero(t), "log": log(t), "stack": stack(t), "stats": stats(t, data), "activity": activity(t, data)}
        cards.update({f"project-{i}": project(t, p, i) for i, p in enumerate(PROJECTS)})
        for name, svg in cards.items():
            open(f"assets/{name}-{mode}.svg", "w").write(svg)
    open("README.md", "w").write(readme())


if __name__ == "__main__":
    main()
