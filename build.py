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
    ("The-Quantum-zoo", "The Quantum Zoo", ["Particle atlas, experiments", "and lessons in plain words."], "JavaScript, CSS, Python", "2026-10"),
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


def serif(x, y, s, fill, size, anchor="start", italic=False, weight=700):
    style = "italic" if italic else "normal"
    return f'<text x="{x}" y="{y}" fill="{fill}" style="font-family:Georgia,\'Times New Roman\',serif;font-style:{style}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>'


def hero(t, phone=False):
    """Logo studio banner: the logo beside the promise, with the pink squares still building."""
    logo = base64.b64encode(open("logo.jpg", "rb").read()).decode()
    w, h = (420, 420) if phone else (840, 300)
    green, rose = "#14362b", "#b23a60"
    body = [f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="9" fill="#f4ead6"/>']
    bx, by, bw, bh = (90, 18, 240, 174) if phone else (30, 50, 276, 200)
    body.append(f'<clipPath id="l"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8"/></clipPath>')
    body.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8" fill="#fdf9ee"/>')
    body.append(f'<image x="{bx}" y="{by}" width="{bw}" height="{bh}" preserveAspectRatio="xMidYMid meet" clip-path="url(#l)" href="data:image/jpeg;base64,{logo}"/>')
    x, a = (210, "middle") if phone else (342, "start")
    top = 246 if phone else 104
    size = 36 if phone else 40
    body.append(serif(x, top, "Ideas, code,", green, size, a))
    body.append(serif(x, top + size + 6, "real solutions.", rose, size, a, italic=True))
    for k, line in enumerate(["Small web apps from India: 3D scenes,", "study tools for students and clean", "pages for real services."]):
        body.append(serif(x, top + size + 46 + k * 24, line, green, 17, a, weight=400))
    shades = ["#e8a19f", "#c96a70", "#a9777a", "#f2cfc9"]
    spots = [(0, 0), (1, 1), (0, 2)]
    for i, (c, r) in enumerate(spots):
        size = 12 if i % 2 else 9
        body.append(sq(w - 24 - c * 18, 16 + r * 18, size, shades[i % 4], i * .18))
        body.append(sq(14 + c * 18, h - 26 - r * 18, size, shades[(i + 1) % 4], i * .18))
    return card(w, h, "".join(body), t, "Digital Builds: ideas, code, real solutions")


def steps(t, phone=False):
    w = 420 if phone else 840
    body = [heading(t, "how I work", "cat process.txt")]
    rows = [("Idea", "Pick a real need", "and write the goal."), ("Code", "Build with AI help,", "mainly Claude."), ("Check", "Test the result and", "decide what ships.")]
    for i, (name, a, b) in enumerate(rows):
        x, y = (24, 62 + i * 70) if phone else (24 + i * 270, 62)
        body.append(f'<rect x="{x}" y="{y}" width="3" height="56" fill="{t["levels"][4]}"/>')
        body.append(sq(x + 16, y + 3, 12, t["levels"][2 + i], i * .5))
        body.append(text(x + 36, y + 14, name, t["ink"], 16, 700))
        body.append(text(x + 16, y + 36, a, t["dim"], 14))
        body.append(text(x + 16, y + 54, b, t["dim"], 14))
    return card(w, 272 if phone else 140, "".join(body), t, "How I work: idea, code, check")


def stack(t, phone=False):
    w, per, step = (420, 3, 126) if phone else (840, 6, 133)
    body = [heading(t, "stack", "ls ~/stack")]
    names = ["HTML", "CSS", "JavaScript", "Three.js", "SVG", "Python"]
    for i, n in enumerate(names):
        x, y = 24 + (i % per) * step, 56 + (i // per) * 36
        body.append(sq(x, y, 14, t["levels"][2 + i % 3], i * .15))
        body.append(text(x + 22, y + 12, n, t["ink"], 15 if phone else 14, 700))
    return card(w, 134 if phone else 96, "".join(body), t, "Tools: " + ", ".join(names))


def streak(days):
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    return best


def stats(t, data, phone=False):
    days = data.get("days") or []
    w = 420 if phone else 840
    body = [heading(t, "stats", "gh repo list")]
    numbers = [(len(PROJECTS), "projects"), (data.get("total", "-"), "contributions"),
               (streak(days) if days else "-", "day best streak")]
    for i, (value, label) in enumerate(numbers):
        x, y = (24 + i * 136, 88) if phone else (24, 82 + i * 48)
        body.append(text(x, y, value, t["levels"][4], 32, 700))
        body.append(text(x if phone else 110, y + 20 if phone else y - 4, label, t["dim"], 12 if phone else 14))
    langs = data["languages"]
    total = sum(v for _, v in langs) or 1
    cells = []
    for i, (_, v) in enumerate(langs):
        cells += [i] * round(v / total * 100)
    cells = (cells + [0] * 100)[:100]
    gx, gy, lx, rx = (24, 136, 196, 396) if phone else (440, 56, 604, 816)
    for k, i in enumerate(cells):
        body.append(sq(gx + (k % 10) * 14, gy + (k // 10) * 14, 12, t["langs"][i], k * .012))
    for i, (name, v) in enumerate(langs):
        y = gy + 16 + i * 28
        body.append(sq(lx, y - 10, 11, t["langs"][i]))
        body.append(text(lx + 20, y, name, t["ink"], 14))
        body.append(text(rx, y, f"{v / total:.0%}", t["dim"], 14, anchor="end"))
    return card(w, 294 if phone else 214, "".join(body), t, "Project count, activity and languages used")


def activity(t, data, phone=False):
    """A year of squares on wide screens, the last six months on phones."""
    days = data.get("days") or []
    w = 420 if phone else 840
    body = [heading(t, "activity", "last 6 months" if phone else "last 12 months")]
    if not days:
        body.append(text(24, 70, "Waiting for the first workflow run", t["dim"], 14))
        return card(w, 100, "".join(body), t, "Activity not loaded yet")
    top = max(n for _, n in days) or 1
    offset = (dt.date.fromisoformat(days[0][0]).weekday() + 1) % 7
    cells = [None] * offset + days
    weeks = [cells[i:i + 7] for i in range(0, len(cells), 7)]
    if phone:
        weeks = weeks[-26:]
    for c, week in enumerate(weeks):
        for r, day in enumerate(week):
            if day is None:
                continue
            level = 0 if not day[1] else min(4, 1 + int(day[1] / top * 3.99))
            body.append(sq(16 + c * 15 if phone else 24 + c * 15, 52 + r * 15, 12, t["levels"][level], c * .03 if level else None))
    shown = sum(d[1] for week in weeks for d in week if d)
    note = f"{shown} contributions"
    body.append(text(w - 24, 180, note, t["dim"], 12, anchor="end"))
    return card(w, 194, "".join(body), t, note)


def project(t, p):
    """A browser window showing the real site, with a button underneath."""
    repo, title, desc, tools, month = p
    shot = base64.b64encode(open(f"shots/{repo}.jpg", "rb").read()).decode()
    body = [sq(18 + k * 16, 13, 9, t["levels"][4 - k]) for k in range(3)]
    body += [text(390, 22, tools, t["dim"], 11, anchor="end"),
             f'<clipPath id="c"><rect x="10" y="34" width="386" height="241" rx="4"/></clipPath>',
             f'<image x="10" y="34" width="386" height="241" clip-path="url(#c)" href="data:image/jpeg;base64,{shot}"/>',
             f'<rect x="10" y="34" width="386" height="241" rx="4" fill="none" stroke="{t["line"]}"/>',
             serif(18, 308, title, t["ink"], 21)]
    for j, line in enumerate(desc):
        body.append(text(18, 334 + j * 21, line, t["dim"], 15))
    body.append(f'<rect x="18" y="372" width="112" height="30" rx="6" fill="{t["levels"][4]}"/>')
    body.append(text(74, 392, "Live site", t["card"], 14, 700, anchor="middle"))
    return card(406, 418, "".join(body), t, f"{title}: {' '.join(desc)}")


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


def picture(name, alt, width="100%", phone=True):
    sources = ""
    if phone:
        sources += (f'<source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/{name}-phone-dark.svg">'
                    f'<source media="(max-width: 600px)" srcset="assets/{name}-phone-light.svg">')
    sources += f'<source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
    return f'<picture>{sources}<img alt="{escape(alt)}" src="assets/{name}-light.svg" width="{width}"></picture>'


def readme():
    out = ["<!-- Developers: this file is generated by build.py. Edit that script, not this README. -->", "",
           picture("hero", "Digital Builds: ideas, code, real solutions"), "",
           "## About", "",
           "I am Digital Builds, based in India. I build small web apps for the browser: 3D scenes, study tools for students and clean pages for real services.",
           "I use AI tools, mainly Claude, to write code faster. I set the goal, test the result and decide what ships. Each project below links to its live site and source code, so you can try it yourself.", "",
           "**Tech:** HTML, CSS, JavaScript, Three.js, SVG, Python (build and profile scripts)", "",
           "## How I use AI", "",
           "I use AI tools, mainly Claude, to write code. I choose what to build, write the goal, test the result and decide what ships. AI helps me build faster. It does not replace testing or judgement.", "",
           '<div align="center">', "",
           picture("steps", "How I work: idea, code, check"), "",
           picture("stack", "HTML, CSS, JavaScript, Three.js, SVG and Python (build and profile scripts)"), "",
           "## Selected work", ""]
    for i, p in enumerate(PROJECTS):
        card_link = picture(f"project-{i}", p[1] + ": " + " ".join(p[2]), "410", phone=False)
        out.append(f'<a href="https://{USER}.github.io/{p[0]}/">{card_link}</a>')
    links = " · ".join(f"[{p[1]}](https://github.com/{USER}/{p[0]})" for p in PROJECTS)
    out += ["", "Select a card to open the live site.", "", f"**Source code:** {links}", "",
            picture("stats", "Projects, contributions and languages"), "",
            picture("activity", "Contribution activity"), "", "</div>", ""]
    return "\n".join(out)


def main():
    data = fetch() if TOKEN else json.load(open("seed.json"))
    os.makedirs("assets", exist_ok=True)
    for old in os.listdir("assets"):
        os.remove(f"assets/{old}")
    for mode, t in THEMES.items():
        for phone in (False, True):
            tag = f"phone-{mode}" if phone else mode
            cards = {"hero": hero(t, phone), "stack": stack(t, phone),
                     "steps": steps(t, phone), "stats": stats(t, data, phone), "activity": activity(t, data, phone)}
            if not phone:
                cards.update({f"project-{i}": project(t, p) for i, p in enumerate(PROJECTS)})
            for name, svg in cards.items():
                open(f"assets/{name}-{tag}.svg", "w").write(svg)
    open("README.md", "w").write(readme())


if __name__ == "__main__":
    main()
