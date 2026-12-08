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


def aurora_sky(months, rng):
    """One continuous meandering curtain; monthly gaussians modulate height/brightness."""
    p1, p2, p3, p4, p5 = (rng.uniform(0, 6.28) for _ in range(5))

    def share_at(x):
        return sum(m["share"] * math.exp(-((x - m["c"]) / (m["w"] * 0.62)) ** 2) for m in months)

    def top(x):
        y = 158 + 20 * math.sin(x / 97 + p1) + 12 * math.sin(x / 41 + p2) + 7 * math.sin(x / 23 + p3)
        return max(104, y - 55 * share_at(x))

    def bot(x):
        return 258 + 5 * math.sin(x / 53 + p4) + 3 * math.sin(x / 17 + p5)

    xa, xb, step = 12, 988, 8
    xs = list(range(xa, xb + 1, step))
    tops = [(x, top(x) + rng.uniform(-3, 3)) for x in xs]
    bots = [(x, bot(x) + rng.uniform(-2, 2)) for x in xs]
    d = (
        f"M{xa},{bots[0][1]:.1f} L" + " L".join(f"{x},{y:.1f}" for x, y in tops)
        + f" L{xb},{bots[-1][1]:.1f} L" + " L".join(f"{x},{y:.1f}" for x, y in reversed(bots)) + " Z"
    )
    hotspots, rays, pink = [], [], []
    for m in months:
        op = 0.15 + 0.45 * m["share"]
        hotspots.append(
            f'<ellipse cx="{m["c"]:.1f}" cy="215" rx="{m["w"] * 0.75:.1f}" ry="75" fill="url(#hotspot)" opacity="{op:.2f}">'
            f'<animate attributeName="opacity" values="{op:.2f};{op * 0.65:.2f};{op:.2f}" '
            f'dur="{rng.uniform(7, 12):.1f}s" repeatCount="indefinite"/></ellipse>'
        )
        seg = [(x, y) for x, y in bots if m["left"] <= x <= m["right"]]
        if seg and m["share"] > 0.25:
            pink.append(
                f'<path d="M' + " L".join(f"{x},{y:.1f}" for x, y in seg)
                + f'" fill="none" stroke="#ff6ec7" stroke-width="1" opacity="{0.22 * m["share"]:.2f}"/>'
            )
    for _ in range(170):
        x = rng.uniform(xa + 2, xb - 2)
        s = min(1, share_at(x))
        if rng.random() > 0.35 + 0.65 * s:
            continue
        y1 = top(x) + rng.uniform(0, 25)
        y2 = bot(x) - rng.uniform(0, 30)
        rays.append(
            f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x + rng.uniform(-2, 2):.1f}" y2="{y2:.1f}" '
            f'stroke="url(#ray)" stroke-width="{rng.uniform(0.7, 1.9):.1f}" '
            f'opacity="{(0.15 + 0.5 * s) * rng.uniform(0.5, 1):.2f}"/>'
        )
    edge = f'<path d="M' + " L".join(f"{x},{y:.1f}" for x, y in bots) + '" fill="none" stroke="#b8ffe3" stroke-width=".8" opacity=".15"/>'
    return (
        f'<clipPath id="curtain"><path d="{d}"/></clipPath>'
        f'<g mask="url(#curtainmask)"><animateTransform attributeName="transform" type="translate" values="0 0;6 0;0 0" dur="19s" repeatCount="indefinite"/>'
        f'<path d="{d}" fill="url(#aurora)"/>'
        f'<g clip-path="url(#curtain)">{"".join(hotspots)}{"".join(rays)}</g>'
        f'{edge}{"".join(pink)}</g>'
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
    farm, meta, labels, turbine_xs = [], [], [], []
    for key, m in months.items():
        if len(m["w"]) < 2:
            continue
        a, b = min(m["w"]), max(m["w"])
        left, right = x0 + a * dx - dx / 2 + 3, x0 + b * dx + dx / 2 - 3
        mr = random.Random(key)
        share = math.sqrt(m["c"] / top_month)
        width = right - left
        meta.append({"c": (left + right) / 2, "w": width, "share": share, "left": left, "right": right})
        n_turb = 1 if width < 55 else (2 if share > 0.45 else 1)
        for i in range(n_turb):
            cx = left + width * (i + 0.5) / n_turb + mr.uniform(-4, 4)
            blade = 9 + 17 * share * mr.uniform(0.75, 1.0)
            hub_y = GROUND - (blade + 14 + 26 * share * mr.uniform(0.7, 1.0))
            farm.append(turbine(cx, hub_y, blade, share, mr))
            turbine_xs.append(cx)
        mname = date.fromisoformat(key + "-01").strftime("%b")
        labels.append(text(MONO, mname.upper(), (left + right) / 2, GROUND + 22, 10, "#3e4555", "middle", ls=1))
    curtains = aurora_sky(meta, random.Random(21))

    # collection line: poles + sagging wires from the farm to a small substation
    turbine_xs.sort()
    wy = GROUND - 12
    supports = [turbine_xs[0] - 10] + [(a + b) / 2 for a, b in zip(turbine_xs, turbine_xs[1:])] + [976]
    grid = []
    for sx in supports[:-1]:
        grid.append(f'<line x1="{sx:.1f}" y1="{GROUND}" x2="{sx:.1f}" y2="{wy}" stroke="#22304f" stroke-width="1"/>')
    for s1, s2 in zip(supports, supports[1:]):
        grid.append(
            f'<path d="M{s1:.1f},{wy} Q{(s1 + s2) / 2:.1f},{wy + 4} {s2:.1f},{wy}" '
            f'fill="none" stroke="#2a3758" stroke-width=".8"/>'
        )
    grid.append(
        f'<line x1="976" y1="{wy}" x2="976" y2="{GROUND - 10}" stroke="#2a3758" stroke-width=".8"/>'
        f'<rect x="968" y="{GROUND - 10}" width="16" height="10" fill="#0b1020" stroke="#2a3758" stroke-width=".8"/>'
        f'<circle cx="972" cy="{GROUND - 11}" r="1.2" fill="#55688f"/>'
        f'<circle cx="980" cy="{GROUND - 11}" r="1.2" fill="#55688f"/>'
        f'<circle cx="976" cy="{GROUND - 5}" r="1.3" fill="#3ddc97">'
        f'<animate attributeName="opacity" values="1;.2;1" dur="2s" repeatCount="indefinite"/></circle>'
    )
    grid_svg = "".join(grid)
    labels.append(text(MONO, "GRID", 976, GROUND + 22, 8, "#3e4555", "middle", ls=1))

    # legend: star brightness scale, sampled at 1 / mid / peak commits
    mid = max(1, round(best / 2))
    legend = (
        text(MONO, "commits/day:", 44, 111, 9, FAINT)
        + f'<circle cx="116" cy="108" r="1.4" fill="#cddcff" opacity=".6"/>'
        + text(MONO, "1", 124, 111, 9, FAINT)
        + f'<circle cx="150" cy="108" r="2.4" fill="#ffffff" opacity=".8"/>'
        + text(MONO, str(mid), 158, 111, 9, FAINT)
        + f'<circle cx="186" cy="108" r="10" fill="url(#halo)" opacity=".5"/>'
        + f'<circle cx="186" cy="108" r="3.8" fill="#ffe2b8"/>'
        + text(MONO, f"{best} = peak", 196, 111, 9, FAINT)
    )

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
      <stop offset="0" stop-color="#d86a9a" stop-opacity="0"/><stop offset=".25" stop-color="#7aa7ff" stop-opacity=".10"/>
      <stop offset=".55" stop-color="#3ddc97" stop-opacity=".30"/><stop offset=".85" stop-color="#52e0a8" stop-opacity=".42"/>
      <stop offset="1" stop-color="#3ddc97" stop-opacity="0"/></linearGradient>
    <radialGradient id="hotspot"><stop offset="0" stop-color="#7ff0c0" stop-opacity=".5"/><stop offset="1" stop-color="#7ff0c0" stop-opacity="0"/></radialGradient>
    <linearGradient id="cfade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".07" stop-color="#fff"/><stop offset=".93" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <mask id="curtainmask"><rect width="{W}" height="{H}" fill="url(#cfade)"/></mask>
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
    {curtains}
    {legend}
    <g fill="#cddcff">{"".join(dust)}</g>
    {"".join(halos)}{"".join(stars)}
    {meteor}
    {"".join(farm)}
    {grid_svg}
    <rect x="0" y="{GROUND}" width="{W}" height="{H - GROUND}" fill="#05070d"/>
    <rect x="0" y="{GROUND}" width="{W}" height="1" fill="url(#groundline)"/>
    {"".join(labels)}
    {text(MONO, f"longest streak · {streak} days    ·    ~{data['total']:,} kWh of clean power (playful: 1 commit = 1 kWh)    ·    {data['followers']:,} followers    ·    rebuilt {today.isoformat()}", W / 2, H - 14, 10, "#333a48", "middle", ls=0.8)}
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