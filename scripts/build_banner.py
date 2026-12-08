#!/usr/bin/env python3
"""Draw a year of GitHub contributions as northern lights over a wind farm.

Pure SVG, no image assets. Run locally (uses `gh auth token`) or in CI with
GITHUB_TOKEN. Output: assets/energy.svg, referenced by the profile README.
"""
import json
import math
import os
import random
import subprocess
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

USER = os.getenv("GITHUB_USERNAME", "cwp0")
ASSETS = Path(__file__).resolve().parent.parent / "assets"
TZ = timezone(timedelta(hours=8))

W, H = 1000, 380
GROUND = 318
INK = "#f4f4f5"
FAINT = "#5d636c"
SERIF_I = "Georgia, 'Times New Roman', serif"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"
SANS_B = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"


def token():
    t = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if t:
        return t.strip()
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()


def fetch():
    q = """query($u:String!){user(login:$u){followers{totalCount}
      contributionsCollection{contributionCalendar{totalContributions
      weeks{contributionDays{date contributionCount}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {token()}", "User-Agent": USER},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        user = json.load(resp)["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    return {
        "followers": user["followers"]["totalCount"],
        "total": cal["totalContributions"],
        "weeks": [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]],
    }


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(font, s, x, y, size, fill, anchor="start", ls=0, italic=False, bold=False):
    style = "font-style:italic;" if italic else ""
    weight = "font-weight:700;" if bold else ""
    ls_attr = f' letter-spacing="{ls}"' if ls else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" fill="{fill}" '
        f'text-anchor="{anchor}" style="{style}{weight}"{ls_attr}>{esc(s)}</text>'
    )


def starfield(rng, n):
    out = []
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, 250)
        rad = rng.choice([0.5, 0.6, 0.7, 0.9, 1.1])
        op = rng.uniform(0.12, 0.5)
        tw = ""
        if rng.random() < 0.1:
            d = rng.uniform(2.5, 6)
            tw = (
                f'<animate attributeName="opacity" values="{op:.2f};{op * 0.2:.2f};{op:.2f}" '
                f'dur="{d:.1f}s" begin="{-rng.uniform(0, d):.1f}s" repeatCount="indefinite"/>'
            )
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad}" fill="#9fb4ff" opacity="{op:.2f}">{tw}</circle>')
    return "".join(out)


def moon_phase(d):
    ref = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
    now = datetime(d.year, d.month, d.day, 12, tzinfo=timezone.utc)
    return ((now - ref).total_seconds() / 86400 / 29.530588853) % 1


def moon(cx, cy, rad, p):
    k = abs(math.cos(2 * math.pi * p)) * rad
    top, bot = f"{cx},{cy - rad}", f"{cx},{cy + rad}"
    if p < 0.5:
        limb, term = 1, 0 if p < 0.25 else 1
    else:
        limb, term = 0, 0 if p < 0.75 else 1
    lit = f"M{top} A{rad},{rad} 0 0 {limb} {bot} A{k:.2f},{rad} 0 0 {term} {top} Z"
    names = ["new moon", "waxing crescent", "first quarter", "waxing gibbous", "full moon",
             "waning gibbous", "last quarter", "waning crescent"]
    name = names[int((p * 8 + 0.5) % 8)]
    illum = round((1 - math.cos(2 * math.pi * p)) / 2 * 100)
    shape = (
        f'<circle cx="{cx}" cy="{cy}" r="{rad * 3.2}" fill="url(#moonglow)"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="#1a2030"/>'
        f'<path d="{lit}" fill="#f3ead2"/>'
    )
    return shape, f"{name} · {illum}%"


def turbine(cx, hub_y, blade, share, rng):
    """Pole + nacelle + 3 rotating blades; busier months spin faster."""
    pole = (
        f'<path d="M{cx - 1.7:.1f},{GROUND} L{cx - 0.8:.1f},{hub_y:.1f} '
        f'L{cx + 0.8:.1f},{hub_y:.1f} L{cx + 1.7:.1f},{GROUND} Z" fill="#1a2440"/>'
    )
    blades = []
    for a in (0, 120, 240):
        blades.append(
            f'<path d="M0,0 C1.8,{-blade * 0.35:.1f} 1.1,{-blade * 0.82:.1f} 0,{-blade:.1f} '
            f'C-1.1,{-blade * 0.82:.1f} -1.8,{-blade * 0.35:.1f} 0,0 Z" '
            f'fill="#55688f" opacity=".9" transform="rotate({a})"/>'
        )
    dur = 16 - 11 * share + rng.uniform(-1, 1)
    rotor = (
        f'<g transform="translate({cx:.1f} {hub_y:.1f})"><g>'
        f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" '
        f'dur="{dur:.1f}s" repeatCount="indefinite"/>'
        f'{"".join(blades)}</g>'
        f'<circle r="1.8" fill="#cddcff"/></g>'
    )
    beacon = ""
    if blade > 20 and rng.random() < 0.5:
        beacon = (
            f'<circle cx="{cx:.1f}" cy="{hub_y - blade - 3:.1f}" r="1.3" fill="#ff5a5a">'
            f'<animate attributeName="opacity" values="1;.15;1" dur="{rng.uniform(1.6, 3):.1f}s" '
            f'repeatCount="indefinite"/></circle>'
        )
    return pole + rotor + beacon


def aurora(left, right, share, rng):
    """A curtain of northern lights above one month; busier = taller & brighter."""
    left, right = left - 6, right + 6
    w = right - left
    top = 168 - 62 * share + rng.uniform(-8, 8)
    bottom = 262
    phase = rng.uniform(0, 6.28)
    n = 8
    pts = []
    for i in range(n + 1):
        x = left + w * i / n
        y = top + 12 * math.sin(i * 1.7 + phase) + rng.uniform(-10, 10)
        pts.append(f"{x:.1f},{y:.1f}")
    shape = f"M{left:.1f},{bottom} L{' L'.join(pts)} L{right:.1f},{bottom} Z"
    rays = []
    for _ in range(int(5 + 12 * share)):
        rx = rng.uniform(left + 2, right - 2)
        rt = top + rng.uniform(-10, 30)
        rays.append(
            f'<line x1="{rx:.1f}" y1="{rt:.1f}" x2="{rx + rng.uniform(-3, 3):.1f}" '
            f'y2="{bottom - rng.uniform(0, 35):.1f}" '
            f'stroke="url(#ray)" stroke-width="{rng.uniform(0.8, 2.0):.1f}" '
            f'opacity="{rng.uniform(0.2, 0.6) * share + 0.05:.2f}"/>'
        )
    return (
        f'<g opacity="{0.16 + 0.55 * share:.2f}">'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="0 0;{rng.uniform(4, 9):.1f} 0;0 0" dur="{rng.uniform(9, 16):.1f}s" repeatCount="indefinite"/>'
        f'<path d="{shape}" fill="url(#aurora)"/>'
        f'{"".join(rays)}'
        f"</g>"
    )


def build(data, today):
    rng = random.Random(11)
    weeks = data["weeks"]
    days = [d for w in weeks for d in w]
    counts = [c for _, c in days]
    peak = max(counts) or 1
    active = sum(1 for c in counts if c)
    best_day, best = max(days, key=lambda d: d[1])
    streak = run = 0
    for c in counts:
        run = run + 1 if c else 0
        streak = max(streak, run)

    # data stars: one per day, GitHub-grid layout + jitter
    x0, x1, y0, y1 = 44, 956, 128, 236
    dx, dy = (x1 - x0) / (len(weeks) - 1), (y1 - y0) / 6
    dust, stars, halos = [], [], []
    for wi, w in enumerate(weeks):
        for d_str, c in w:
            di = (date.fromisoformat(d_str).weekday() + 1) % 7
            jr = random.Random(d_str)
            x = x0 + wi * dx + jr.uniform(-4.5, 4.5)
            y = y0 + di * dy + jr.uniform(-5, 5)
            if not c:
                dust.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r=".8" opacity="{jr.uniform(.08, .2):.2f}"/>')
                continue
            s = math.sqrt(c / peak)
            rad = 1.2 + 2.6 * s
            op = 0.55 + 0.45 * s
            col = "#ffe2b8" if s > 0.6 else "#ffffff" if s > 0.3 else "#cddcff"
            dur = jr.uniform(2.4, 6)
            stars.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad:.2f}" fill="{col}" opacity="{op:.2f}">'
                f'<animate attributeName="opacity" values="{op:.2f};{op * .45:.2f};{op:.2f}" dur="{dur:.1f}s" '
                f'begin="{-jr.uniform(0, dur):.1f}s" repeatCount="indefinite"/></circle>'
            )
            if s > 0.3:
                halos.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad * 4:.1f}" fill="url(#halo)" opacity="{s:.2f}"/>')
                g = rad * 3.4
                halos.append(
                    f'<path d="M{x:.1f},{y - g:.1f} L{x + .7:.1f},{y:.1f} L{x:.1f},{y + g:.1f} L{x - .7:.1f},{y:.1f} Z '
                    f'M{x - g:.1f},{y:.1f} L{x:.1f},{y - .7:.1f} L{x + g:.1f},{y:.1f} L{x:.1f},{y + .7:.1f} Z" '
                    f'fill="#fff" opacity="{.5 * s:.2f}"/>'
                )

    # farm: per month, turbines sized/spun by commits + solar arrays lit by activity
    months = {}
    for wi, w in enumerate(weeks):
        for d_str, c in w:
            m = months.setdefault(d_str[:7], {"c": 0, "w": set()})
            m["c"] += c
            m["w"].add(wi)
    top_month = max(m["c"] for m in months.values()) or 1
    farm, curtains, labels = [], [], []
    for key, m in months.items():
        if len(m["w"]) < 2:
            continue
        a, b = min(m["w"]), max(m["w"])
        left, right = x0 + a * dx - dx / 2 + 3, x0 + b * dx + dx / 2 - 3
        mr = random.Random(key)
        share = math.sqrt(m["c"] / top_month)
        width = right - left
        curtains.append(aurora(left, right, share, mr))
        n_turb = 1 if width < 55 else (2 if share > 0.45 else 1)
        for i in range(n_turb):
            cx = left + width * (i + 0.5) / n_turb + mr.uniform(-4, 4)
            blade = 9 + 17 * share * mr.uniform(0.75, 1.0)
            hub_y = GROUND - (blade + 14 + 26 * share * mr.uniform(0.7, 1.0))
            farm.append(turbine(cx, hub_y, blade, share, mr))
        mname = date.fromisoformat(key + "-01").strftime("%b")
        labels.append(text(MONO, mname.upper(), (left + right) / 2, GROUND + 22, 10, "#3e4555", "middle", ls=1))

    # stats + moon, fixed centers to avoid font metrics
    phase = moon_phase(today)
    moon_shape, moon_label = moon(930, 58, 11, phase)
    moon_label = moon_label.split(" · ")[0]
    peak_label = "PEAK · " + date.fromisoformat(best_day).strftime("%b %d").upper()
    stats_svg = []
    for cx, value, label in ((596, f"{data['total']:,}", "CONTRIBUTIONS"),
                             (700, str(active), "ACTIVE DAYS"),
                             (810, str(best), peak_label)):
        stats_svg.append(text(SANS_B, value, cx, 68, 26, INK, "middle", bold=True))
        stats_svg.append(text(MONO, label, cx, 88, 10, FAINT, "middle", ls=1.2))
    stats_svg.append(moon_shape)
    stats_svg.append(text(MONO, moon_label.upper(), 956, 88, 9, FAINT, "end", ls=0.8))

    meteor = (
        '<g opacity="0">'
        '<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.27;0.29;0.35;0.37;1" dur="11s" repeatCount="indefinite"/>'
        '<g><animateTransform attributeName="transform" type="translate" values="0 0;0 0;260 95;260 95" '
        'keyTimes="0;0.27;0.37;1" dur="11s" repeatCount="indefinite"/>'
        '<line x1="160" y1="96" x2="230" y2="121" stroke="url(#meteor)" stroke-width="1.6" stroke-linecap="round"/></g></g>'
    )

    body = f"""
  <defs>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>
    <linearGradient id="night" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#03050b"/><stop offset=".7" stop-color="#0a1226"/><stop offset="1" stop-color="#141c38"/></linearGradient>
    <radialGradient id="halo"><stop offset="0" stop-color="#cfe0ff" stop-opacity=".35"/><stop offset="1" stop-color="#cfe0ff" stop-opacity="0"/></radialGradient>
    <radialGradient id="moonglow"><stop offset="0" stop-color="#f3ead2" stop-opacity=".18"/><stop offset="1" stop-color="#f3ead2" stop-opacity="0"/></radialGradient>
    <radialGradient id="farmglow" cx=".5" cy="1" r=".7"><stop offset="0" stop-color="#3ddc97" stop-opacity=".1"/><stop offset="1" stop-color="#3ddc97" stop-opacity="0"/></radialGradient>
    <linearGradient id="aurora" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#7aa7ff" stop-opacity="0"/><stop offset=".45" stop-color="#3ddc97" stop-opacity=".28"/>
      <stop offset=".8" stop-color="#3ddc97" stop-opacity=".45"/><stop offset="1" stop-color="#3ddc97" stop-opacity="0"/></linearGradient>
    <linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3ddc97" stop-opacity="0"/><stop offset=".75" stop-color="#b8ffe3" stop-opacity=".7"/><stop offset="1" stop-color="#b8ffe3" stop-opacity="0"/></linearGradient>
    <linearGradient id="meteor" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>
    <linearGradient id="groundline" x1="0" x2="1"><stop offset="0" stop-color="#3a4a78" stop-opacity="0"/>
      <stop offset=".5" stop-color="#5a6ea8" stop-opacity=".7"/><stop offset="1" stop-color="#3a4a78" stop-opacity="0"/></linearGradient>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#night)"/>
    {starfield(rng, 90)}
    <rect y="180" width="{W}" height="{GROUND - 180}" fill="url(#farmglow)"/>
    {text(SERIF_I, "a year of commits, as northern lights", 44, 66, 27, INK, italic=True)}
    {text(MONO, "one star per day · brighter = busier · taller aurora = busier months", 44, 90, 11.5, FAINT)}
    {"".join(stats_svg)}
    {"".join(curtains)}
    <g fill="#cddcff">{"".join(dust)}</g>
    {"".join(halos)}{"".join(stars)}
    {meteor}
    {"".join(farm)}
    <rect x="0" y="{GROUND}" width="{W}" height="{H - GROUND}" fill="#05070d"/>
    <rect x="0" y="{GROUND}" width="{W}" height="1" fill="url(#groundline)"/>
    {"".join(labels)}
    {text(MONO, f"longest streak · {streak} days    ·    ~{data['total']:,} kWh of clean power    ·    {data['followers']:,} followers    ·    rebuilt {today.isoformat()}", W / 2, H - 14, 10, "#333a48", "middle", ls=0.8)}
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="#fff" stroke-opacity=".08"/>
"""
    title = f"{data['total']:,} contributions in the last year, drawn as northern lights over a wind farm"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">'
        f"<title>{esc(title)}</title>{body}</svg>\n"
    )


def main():
    data = fetch()
    today = datetime.now(TZ).date()
    ASSETS.mkdir(exist_ok=True)
    out = ASSETS / "energy.svg"
    content = build(data, today)
    out.write_text(content)
    print(f"{out.name}  {len(content) / 1024:.1f} KB  ({data['total']} contributions)")


if __name__ == "__main__":
    main()