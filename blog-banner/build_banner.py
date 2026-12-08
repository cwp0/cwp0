#!/usr/bin/env python3
"""General-purpose tech banner (2000x400) for the blog header.

Starry night band with gold circuit edges and four densely scattered
ecosystem clusters (Java / Python / AI agents at center / frontend),
no mascot and no captions — logos only, like the reference Go banner.
All logos are vendored under icons/ (devicon v2.16.0 originals,
simple-icons 13.21.0/15.6.0 marks, official Qoder/Manus/Qwen assets).
Placement is a seeded jittered grid packed to near-touching: every
cell filled, rotated-rectangle SAT tests with a 1.5px gap keep logos
just kissing without overlap, like the reference band.
"""
import base64
import math
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ICONS = ROOT / "icons"
W, H = 2000, 400
GOLD = "#C9A227"
rng = random.Random(20261209)

ZONES = {
    "java":     dict(x0=120,  x1=530,  cols=4, rows=4),
    "python":   dict(x0=530,  x1=850,  cols=3, rows=4),
    "ai":       dict(x0=850,  x1=1150, cols=3, rows=4),
    "frontend": dict(x0=1150, x1=1880, cols=6, rows=3),
}

# key, file, kind, brand fill (mono marks), tile background, wide wordmark, zone
LOGOS = [
    ("java", "java-original.svg", "svg", None, None, False, "java"),
    ("spring", "spring-original.svg", "svg", None, None, False, "java"),
    ("springboot", "si-springboot.svg", "mono", "#6DB33F", None, False, "java"),
    ("intellij", "intellij-original.svg", "svg", None, None, False, "java"),
    ("maven", "apachemaven.svg", "mono", "#C71A36", None, False, "java"),
    ("gradle", "gradle-original.svg", "svg", None, None, False, "java"),
    ("mysql", "mysql-original.svg", "svg", None, None, True, "java"),
    ("redis", "redis-original.svg", "svg", None, None, False, "java"),
    ("kafka", "apachekafka.svg", "mono", "#D8D8E0", None, False, "java"),
    ("rocketmq", "si-apacherocketmq.svg", "mono", "#D77310", None, False, "java"),
    ("elasticsearch", "elasticsearch-original.svg", "svg", None, None, False, "java"),
    ("docker", "docker-original.svg", "svg", None, None, False, "java"),
    ("kubernetes", "kubernetes-plain.svg", "svg", None, None, False, "java"),
    ("grpc", "grpc.svg", "mono", "#38BDC9", None, False, "java"),
    ("tomcat", "tomcat-original.svg", "svg", None, None, False, "java"),
    ("jenkins", "jenkins-original.svg", "svg", None, None, False, "java"),
    ("python", "python-original.svg", "svg", None, None, False, "python"),
    ("pycharm", "pycharm-original.svg", "svg", None, None, False, "python"),
    ("fastapi", "fastapi-original.svg", "svg", None, None, False, "python"),
    ("django", "django-plain.svg", "mono", "#44B78B", None, True, "python"),
    ("flask", "flask-original.svg", "svg", None, "#FFFFFF", False, "python"),
    ("conda", "si-anaconda.svg", "mono", "#43B02A", None, False, "python"),
    ("pytorch", "pytorch-original.svg", "svg", None, None, False, "python"),
    ("tensorflow", "tensorflow-original.svg", "svg", None, None, False, "python"),
    ("pandas", "pandas-original.svg", "svg", None, None, False, "python"),
    ("numpy", "numpy-original.svg", "svg", None, None, False, "python"),
    ("jupyter", "jupyter-original.svg", "svg", None, None, False, "python"),
    ("scikitlearn", "si-scikitlearn.svg", "mono", "#F89939", None, False, "python"),
    ("claude", "si-claude.svg", "mono", "#D97757", None, False, "ai"),
    ("qoder", "si-qoder.svg", "svg", None, None, False, "ai"),
    ("qwen", "qwen-mark.png", "raster", None, "#FFFFFF", False, "ai"),
    ("codex", "openai.svg", "mono", "#FFFFFF", None, False, "ai"),
    ("ollama", "si-ollama.svg", "mono", "#FFFFFF", None, False, "ai"),
    ("manus", "si-manus.svg", "svg", None, None, False, "ai"),
    ("huggingface", "si-huggingface.svg", "mono", "#FFD21E", None, False, "ai"),
    ("mcp", "si-modelcontextprotocol.svg", "mono", "#FFFFFF", None, False, "ai"),
    ("langchain", "langchain.svg", "mono", "#45D6C0", None, False, "ai"),
    ("gemini", "si-googlegemini.svg", "mono", "#4E82EE", None, False, "ai"),
    ("copilot", "si-githubcopilot.svg", "mono", "#FFFFFF", None, False, "ai"),
    ("perplexity", "si-perplexity.svg", "mono", "#20B8CD", None, False, "ai"),
    ("javascript", "javascript-original.svg", "svg", None, None, False, "frontend"),
    ("typescript", "typescript-original.svg", "svg", None, None, False, "frontend"),
    ("vue", "vuejs-original.svg", "svg", None, None, False, "frontend"),
    ("react", "react-original.svg", "svg", None, None, False, "frontend"),
    ("nodejs", "nodejs-original.svg", "svg", None, None, False, "frontend"),
    ("nextjs", "si-nextdotjs.svg", "mono", "#FFFFFF", None, False, "frontend"),
    ("nuxt", "si-nuxtdotjs.svg", "mono", "#00DC82", None, False, "frontend"),
    ("vite", "vite-original.svg", "svg", None, None, False, "frontend"),
    ("webpack", "webpack-original.svg", "svg", None, None, False, "frontend"),
    ("html5", "html5-original.svg", "svg", None, None, False, "frontend"),
    ("css3", "css3-original.svg", "svg", None, None, False, "frontend"),
    ("tailwind", "tailwindcss-original.svg", "svg", None, None, False, "frontend"),
    ("sass", "si-sass.svg", "mono", "#CC6699", None, False, "frontend"),
    ("electron", "si-electron.svg", "mono", "#9FEAF9", None, False, "frontend"),
    ("npm", "npm-original-wordmark.svg", "svg", None, None, True, "frontend"),
    ("bootstrap", "bootstrap-plain.svg", "mono", "#7952B3", None, False, "frontend"),
    ("threejs", "threejs-original.svg", "mono", "#E8EAF2", None, False, "frontend"),
    ("astro", "si-astro.svg", "mono", "#FF5D01", None, False, "frontend"),
]

# dark brand fills that vanish on the night background -> readable variants
OVERRIDES = {
    "mysql": {"#00618A": "#5FB4E5"},
    "gradle": {"#02303A": "#4DC9B0"},
    "pandas": {"#130754": "#8FA0FF"},
    "vue": {"#35495E": "#5B7FBF"},
    "jupyter": {"#4E4E4E": "#9AA0A6"},
    "elasticsearch": {"#343741": "#8A90A0"},
    "vite": {"#006BFF": "#418CFF"},
}


def inner_svg(path, prefix):
    raw = path.read_text()
    raw = re.sub(r"<\?xml.*?\?>", "", raw, flags=re.S)
    raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    raw = re.sub(r"<!DOCTYPE.*?>", "", raw, flags=re.S)
    m = re.search(r"<svg[^>]*viewBox=\"([^\"]+)\"", raw)
    vb = m.group(1) if m else "0 0 128 128"
    body = raw[raw.index(">", raw.index("<svg")) + 1: raw.rindex("</svg>")]
    body = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}-{m.group(1)}"', body)
    body = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}-{m.group(1)})', body)
    body = re.sub(r'(xlink:href|href)="#([^"]+)"', lambda m: f'{m.group(1)}="#{prefix}-{m.group(2)}"', body)
    return vb, body.strip()


def logo_markup(key, fname, kind, fill, tile, size):
    if kind == "raster":
        b64 = base64.b64encode((ICONS / fname).read_bytes()).decode()
        ip = size * 0.10
        body = (f'<rect x="0" y="0" width="{size}" height="{size}" rx="{size*0.22}" fill="{tile}"/>'
                f'<image x="{ip}" y="{ip}" width="{size-2*ip}" height="{size-2*ip}" '
                f'preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{b64}"/>')
        return f"0 0 {size} {size}", body
    vb, body = inner_svg(ICONS / fname, key)
    for old, new in OVERRIDES.get(key, {}).items():
        body = re.sub(re.escape(old), new, body, flags=re.I)
    if kind == "mono":
        body = f'<g fill="{fill}">{body}</g>'
    if tile:
        pad = size * 0.14
        s = (size - 2 * pad) / float(vb.split()[2])
        body = (f'<rect x="0" y="0" width="{size}" height="{size}" rx="{size*0.22}" fill="{tile}"/>'
                f'<g transform="translate({pad},{pad}) scale({s:.4f})">{body}</g>')
        vb = f"0 0 {size} {size}"
    return vb, body


def circuits(side):
    out = []
    for i in range(15):
        y = 12 + i * 26 + rng.uniform(-4, 4)
        l1 = rng.uniform(28, 92)
        dy = rng.choice([-1, 1]) * rng.uniform(10, 22)
        l2 = rng.uniform(18, 64)
        x2, y2 = l1 + abs(dy), y + dy
        x3 = x2 + l2
        out.append(f'<path d="M0 {y:.1f} H{l1:.1f} L{x2:.1f} {y2:.1f} H{x3:.1f}" '
                   f'fill="none" stroke="{GOLD}" stroke-width="1.6"/>')
        out.append(f'<circle cx="{x3:.1f}" cy="{y2:.1f}" r="3.1" fill="{GOLD}"/>')
        if rng.random() < 0.45:
            yb = y2 + rng.choice([-1, 1]) * 9
            out.append(f'<path d="M{x2-8:.1f} {y2:.1f} L{x2-14:.1f} {yb:.1f} H{x2-26:.1f}" '
                       f'fill="none" stroke="{GOLD}" stroke-width="1.2" opacity="0.75"/>')
            out.append(f'<circle cx="{x2-26:.1f}" cy="{yb:.1f}" r="2.2" fill="{GOLD}" opacity="0.8"/>')
    g = "".join(out)
    if side == "right":
        return f'<g transform="translate({W},0) scale(-1,1)">{g}</g>'
    return f"<g>{g}</g>"


def corners(cx, cy, w, h, rot):
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    hw, hh = w / 2, h / 2
    return [(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)
            for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]


def hit(a, b):
    for ca, cb in ((a, b), (b, a)):
        for i in range(2):
            ax = (ca[(i + 1) % 4][0] - ca[i][0], ca[(i + 1) % 4][1] - ca[i][1])
            pa = [p[0] * ax[0] + p[1] * ax[1] for p in ca]
            pb = [p[0] * ax[0] + p[1] * ax[1] for p in cb]
            if max(pa) < min(pb) or max(pb) < min(pa):
                return False
    return True


def scatter():
    placed = []
    boxes = []
    gap = 1.5
    for zone, cfg in ZONES.items():
        members = [l for l in LOGOS if l[6] == zone]
        rng.shuffle(members)
        cw = (cfg["x1"] - cfg["x0"]) / cfg["cols"]
        ch = (394 - 6) / cfg["rows"]
        cells = [(c, r) for r in range(cfg["rows"]) for c in range(cfg["cols"])]
        for (key, fname, kind, fill, tile, wide, _), (c, r) in zip(members, cells):
            vb, body = logo_markup(key, fname, kind, fill, tile, 80)
            nums = [float(v) for v in vb.split()]
            ar = nums[2] / nums[3]
            w0, h0 = (ar, 1.0) if ar >= 1 else (1.0, 1.0 / ar)
            ok = None
            size = 80
            for shrink in range(7):
                rot = rng.uniform(-7, 7) if wide else rng.uniform(-16, 16)
                ca, sa = abs(math.cos(math.radians(rot))), abs(math.sin(math.radians(rot)))
                bw_per, bh_per = w0 * ca + h0 * sa, w0 * sa + h0 * ca
                size = min(cw / bw_per, ch / bh_per) * rng.uniform(0.80, 0.99)
                vb, body = logo_markup(key, fname, kind, fill, tile, size)
                w, h = size * w0, size * h0
                bw, bh = size * bw_per, size * bh_per
                jx = (cw - bw) / 2 * 0.9
                jy = (ch - bh) / 2 * 0.9
                for _ in range(40):
                    cx = cfg["x0"] + cw * (c + 0.5) + rng.uniform(-jx, jx)
                    cy = 6 + ch * (r + 0.5) + rng.uniform(-jy, jy)
                    cand = corners(cx, cy, w + 2 * gap, h + 2 * gap, rot)
                    if not any(hit(cand, cb) for cb in boxes):
                        ok = (cx, cy)
                        break
                if ok:
                    break
            if not ok:
                print("DROPPED", key)
                continue
            cx, cy = ok
            boxes.append(corners(cx, cy, w + 2 * gap, h + 2 * gap, rot))
            placed.append(
                f'<g class="lg" data-key="{key}" data-zone="{zone}" data-cx="{cx:.1f}" data-cy="{cy:.1f}" '
                f'data-rot="{rot:.1f}" data-w="{w:.1f}" data-h="{h:.1f}" '
                f'transform="translate({cx:.1f},{cy:.1f}) rotate({rot:.1f}) translate({-w/2:.1f},{-h/2:.1f})">'
                f'<svg width="{w:.1f}" height="{h:.1f}" viewBox="{vb}" preserveAspectRatio="xMidYMid meet" overflow="visible">{body}</svg></g>')
    return placed


def main():
    stars = []
    for i in range(150):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(0.5, 1.5)
        o = rng.uniform(0.15, 0.75)
        stars.append(f'<circle class="st" data-i="{i}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="#FFFFFF" opacity="{o:.2f}"/>')

    placed = scatter()
    cir_l, cir_r = circuits('left'), circuits('right')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="ui-monospace,Menlo,Consolas,monospace">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#04060E"/><stop offset="0.55" stop-color="#0A1226"/><stop offset="1" stop-color="#131C38"/>
</linearGradient>
<radialGradient id="center-glow" cx="0.5" cy="0.5" r="0.5">
<stop offset="0" stop-color="#3A4E8C" stop-opacity="0.5"/><stop offset="0.7" stop-color="#22305C" stop-opacity="0.2"/><stop offset="1" stop-color="#0A1226" stop-opacity="0"/>
</radialGradient>
<filter id="cir-glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.4"/></filter>
</defs>
<rect id="bgrect" width="{W}" height="{H}" fill="url(#bg)"/>
<g id="stars">{''.join(stars)}</g>
<circle id="hero-halo" cx="1000" cy="200" r="170" fill="url(#center-glow)"/>
<g id="cir-glow-layer" filter="url(#cir-glow)" opacity="0.5">{cir_l}{cir_r}</g>
<g id="circuits" opacity="0.9">{cir_l}{cir_r}</g>
<g id="logos">{''.join(placed)}</g>
</svg>'''
    out = ROOT / "banner.svg"
    out.write_text(svg)
    print(f"banner.svg {out.stat().st_size/1024:.1f} KB, {len(placed)}/{len(LOGOS)} logos placed")


if __name__ == "__main__":
    main()