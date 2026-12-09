#!/usr/bin/env python3
"""Draw the tech-stack card: language share bars + a tool marquee that locks into a
grid snake, runs a right-angled loop around the language block, and dissolves back.

Tools are a fixed curated list; icons are vendored in assets/stack-icons so they can
never drift. Repo counts come from deterministic manifest parsing (no LLM): pom.xml
artifactIds, package.json dependency keys, requirements/pyproject package names,
Dockerfile/compose image fields, workflow presence, and Hexo generator meta.
Pure SVG + SMIL. Output: assets/stack.svg, referenced by the profile README.
"""
import base64
import json
import os
import re
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

USER = os.getenv("GITHUB_USERNAME", "cwp0")
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ICONS = ASSETS / "stack-icons"

W, H = 1000, 252
INK = "#f4f4f5"
FAINT = "#5d636c"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"
EXCLUDE_LANG = {"HTML", "CSS", "SCSS", "Less", "Sass", "Stylus", "Markdown", "MDX"}

# name, icon slug, brand color (lightened where the brand mark is too dark for night bg)
TOOLS = [
    ("MySQL", "mysql", "#4479A1"),
    ("Redis", "redis", "#DC382D"),
    ("PostgreSQL", "postgresql", "#4169E1"),
    ("Kafka", "apachekafka", "#d8d8e0"),
    ("Spring", "spring", "#6DB33F"),
    ("gRPC", "grpc", "#38BDC9"),
    ("Docker", "docker", "#2496ED"),
    ("Kubernetes", "kubernetes", "#326CE5"),
    ("Nginx", "nginx", "#009639"),
    ("Maven", "apachemaven", "#C71A36"),
    ("Node.js", "nodedotjs", "#5FA04E"),
    ("webpack", "webpack", "#8DD6F9"),
    ("Hexo", "hexo", "#0E83CD"),
    ("GitHub Actions", "githubactions", "#2088FF"),
    ("LangChain", "langchain", "#45D6C0"),
    ("OpenAI", "openai", "#10A37F"),
]

POM_KW = {
    "MySQL": ("mysql-connector",),
    "Redis": ("data-redis", "jedis", "lettuce", "redisson"),
    "Kafka": ("kafka-clients", "spring-kafka"),
    "PostgreSQL": ("postgresql",),
    "gRPC": ("grpc",),
}
PKG_KW = {
    "MySQL": ("mysql2", "mysql", "sequelize", "typeorm"),
    "Redis": ("redis", "ioredis"),
    "Kafka": ("kafkajs",),
    "PostgreSQL": ("pg", "postgres"),
    "gRPC": ("@grpc/grpc-js", "grpc"),
    "webpack": ("webpack",),
    "Hexo": ("hexo",),
    "LangChain": ("langchain", "@langchain/core", "@langchain/openai", "@langchain/community"),
    "OpenAI": ("openai",),
}
PY_KW = {
    "MySQL": ("pymysql", "mysql-connector-python", "mysqlclient"),
    "Redis": ("redis",),
    "Kafka": ("kafka-python", "confluent-kafka"),
    "PostgreSQL": ("psycopg2", "psycopg2-binary", "asyncpg"),
    "gRPC": ("grpcio",),
    "LangChain": ("langchain", "langchain-openai", "langchain-community"),
    "OpenAI": ("openai",),
}
IMAGE_KW = {
    "MySQL": ("mysql", "mariadb"),
    "Redis": ("redis",),
    "Kafka": ("kafka",),
    "Nginx": ("nginx",),
    "PostgreSQL": ("postgres",),
}


def token():
    t = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if t:
        return t.strip()
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()


TOK = token()


def api(url):
    req = urllib.request.Request(url, headers={"Authorization": f"bearer {TOK}", "User-Agent": USER})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def graphql(q, vars):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": vars}).encode(),
        headers={"Authorization": f"bearer {TOK}", "User-Agent": USER},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["data"]


def content(repo, branch, path):
    try:
        d = api(f"https://api.github.com/repos/{USER}/{repo}/contents/{path}?ref={branch}")
        return base64.b64decode(d["content"]).decode("utf-8", "replace")
    except Exception:
        return ""


def detect(repos):
    counts = {name: 0 for name, _, _ in TOOLS}
    for r in repos:
        name = r["name"]
        branch = r["defaultBranchRef"]["name"] if r["defaultBranchRef"] else "main"
        try:
            tree = api(f"https://api.github.com/repos/{USER}/{name}/git/trees/{branch}?recursive=1")["tree"]
        except Exception:
            continue
        paths = [t["path"] for t in tree if t["type"] == "blob"]
        found = set()
        if any(p.endswith("pom.xml") for p in paths):
            found.add("Maven")
        if any(p.endswith("package.json") for p in paths):
            found.add("Node.js")
        if any(p.startswith(".github/workflows/") for p in paths):
            found.add("GitHub Actions")
        if any(p.split("/")[-1] in ("Dockerfile", "docker-compose.yml", "compose.yaml") for p in paths):
            found.add("Docker")
        if any(p.split("/")[-1] == "nginx.conf" for p in paths):
            found.add("Nginx")
        if any(p.endswith("Chart.yaml") or p.split("/")[-1] == "kustomization.yaml" for p in paths):
            found.add("Kubernetes")
        for p in paths:
            base = p.split("/")[-1]
            if base.endswith((".yml", ".yaml")) and p.count("/") <= 2:
                if re.search(r"kind:\s*(Deployment|StatefulSet|DaemonSet|Ingress)", content(name, branch, p)):
                    found.add("Kubernetes")
            if base == "pom.xml":
                try:
                    root = ET.fromstring(content(name, branch, p))
                except Exception:
                    continue
                arts = [e.text or "" for e in root.iter() if e.tag.endswith("artifactId")]
                groups = [e.text or "" for e in root.iter() if e.tag.endswith("groupId")]
                if any(g.startswith("org.springframework") for g in groups):
                    found.add("Spring")
                for tool, kws in POM_KW.items():
                    if any(k in a for a in arts for k in kws):
                        found.add(tool)
            elif base in ("build.gradle", "build.gradle.kts"):
                c = content(name, branch, p).lower()
                if "org.springframework" in c:
                    found.add("Spring")
                for tool, kws in POM_KW.items():
                    if any(k in c for k in kws):
                        found.add(tool)
            elif base == "package.json":
                try:
                    pkg = json.loads(content(name, branch, p))
                except Exception:
                    continue
                deps = set(pkg.get("dependencies", {})) | set(pkg.get("devDependencies", {}))
                for tool, kws in PKG_KW.items():
                    if deps & set(kws):
                        found.add(tool)
            elif base in ("requirements.txt", "pyproject.toml"):
                c = content(name, branch, p).lower()
                names = set(re.findall(r"^([a-z0-9_\-\.]+)\s*[=<>~\[]", c, re.M))
                names |= set(re.findall(r'"([a-z0-9_\-\.]+)[=<>~\[]', c))
                names |= set(re.findall(r"^\s*([a-z0-9_\-\.]+)\s*=", c, re.M))
                for tool, kws in PY_KW.items():
                    if names & set(kws):
                        found.add(tool)
            elif base in ("Dockerfile", "docker-compose.yml", "compose.yaml"):
                c = content(name, branch, p).lower()
                imgs = re.findall(r"(?:from|image:)\s*([a-z0-9_\-\.\/:]+)", c)
                for tool, kws in IMAGE_KW.items():
                    if any(k in i.split("/")[-1].split(":")[0] for i in imgs for k in kws):
                        found.add(tool)
            elif base == "index.html" and p.count("/") == 0:
                if re.search(r'<meta[^>]+generator[^>]+hexo', content(name, branch, p), re.I):
                    found.add("Hexo")
            elif base.startswith("application.") and base.endswith((".yml", ".yaml", ".properties")):
                c = content(name, branch, p).lower()
                if "spring:" in c or "spring." in c:
                    found.add("Spring")
                if "redis" in c:
                    found.add("Redis")
                if "kafka" in c:
                    found.add("Kafka")
                if "jdbc:mysql" in c:
                    found.add("MySQL")
                if "jdbc:postgresql" in c:
                    found.add("PostgreSQL")
        for t in found:
            if t in counts:
                counts[t] += 1
    return counts


def languages(repos):
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            if n in EXCLUDE_LANG:
                continue
            d = langs.setdefault(n, {"size": 0, "color": e["node"]["color"]})
            d["size"] += e["size"]
    total = sum(d["size"] for d in langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1]["size"])[:4]
    return [(n, d["size"] / total, d["color"] or "#8b8b8b") for n, d in top]


def icon_el(slug, color):
    tag = re.search(r"<path\b[^>]*>", (ICONS / f"{slug}.svg").read_text()).group(0)
    d = re.search(r'd="([^"]+)"', tag).group(1)
    fr = ' fill-rule="evenodd"' if 'fill-rule="evenodd"' in tag else ""
    return f'<path d="{d}" fill="{color}"{fr}/>'


def icon_at(slug, color):
    if slug == "mysql":
        return (f'<svg x="0" y="0" width="20" height="20.4" viewBox="13 3 10 10.2">'
                f'{icon_el(slug, color)}</svg>')
    if slug == "grpc":
        return (f'<svg x="0" y="0" width="20" height="20" viewBox="0 38.03 38.31 17.74">'
                f'{icon_el(slug, color)}</svg>')
    return icon_el(slug, color)


def bars(languages):
    out = []
    for i, (name, share, color) in enumerate(languages):
        y = 60 + i * 22
        w = max(6, 730 * share)
        begin = 0.15 * i
        out.append(
            f'<text x="44" y="{y}" font-family="{MONO}" font-size="11" fill="#cddcff">{name}</text>'
            f'<rect x="150" y="{y - 9}" width="730" height="8" rx="4" fill="#16203c"/>'
            f'<rect x="150" y="{y - 9}" width="0" height="8" rx="4" fill="{color}">'
            f'<animate attributeName="width" from="0" to="{w:.1f}" dur="0.9s" begin="{begin:.2f}s" fill="freeze" '
            f'calcMode="spline" keySplines="0.2 0.8 0.2 1" keyTimes="0;1"/>'
            f'<animate attributeName="opacity" values="0.85;1;0.85" dur="4s" begin="{begin + 1:.2f}s" repeatCount="indefinite"/></rect>'
            f'<text x="956" y="{y}" font-family="{MONO}" font-size="10" fill="{FAINT}" text-anchor="end" opacity="0">'
            f'{share * 100:.1f}%<animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="{begin + 0.7:.2f}s" fill="freeze"/></text>'
        )
    return "".join(out)


def band(counts, n_repos):
    """Pause-free cycle: marquee cruises, locks into a compact snake centered below the
    language block, runs two right-angled grid laps, dissolves back into the marquee."""
    n = len(TOOLS)
    chip_w = 168
    span = chip_w * n
    v = 28 if span <= 840 else 40 if span <= 2016 else 56
    T = 26.5 + span / v
    stop = -8 * v
    swap = [(i * chip_w + stop) % span for i in range(n)]
    spl = "0 0 1 1;0.4 0 0.2 1;0 0 1 1;0.4 0 0.2 1;0 0 1 1"
    k8, k345 = 8 / T, 34.5 / T
    kswap = f"0;{k8 - 0.0001:.5f};{k8 + 0.0001:.5f};{k345 - 0.0001:.5f};{k345 + 0.0001:.5f};1"
    kgrid = f"0;{k8:.5f};{9.5 / T:.5f};{33 / T:.5f};{k345:.5f};1"

    grid = (
        f'<defs><pattern id="grid-d" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M24 0H0V24" fill="none" stroke="#94a3c8" stroke-opacity=".07" stroke-width="1"/></pattern></defs>'
        f'<rect width="{W}" height="{H}" fill="url(#grid-d)" opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kgrid}" dur="{T}s" repeatCount="indefinite"/></rect>'
        f'<g><animate attributeName="opacity" values="1;1;0;0;1;1" keyTimes="{kgrid}" dur="{T}s" repeatCount="indefinite"/>'
        f'<line x1="44" y1="150" x2="956" y2="150" stroke="#1a2440" stroke-width="1"/>'
        f'<text x="44" y="172" font-family="{MONO}" font-size="10" fill="{FAINT}" letter-spacing="1.2">TOOLS · REPOS USING THEM</text></g>'
    )

    chips = []
    for i, (name, slug, color) in enumerate(TOOLS):
        x = i * chip_w
        chips.append(
            f'<g transform="translate({x} 186) scale(0.8333)">{icon_at(slug, color)}</g>'
            f'<text x="{x + 30}" y="200" font-family="{MONO}" font-size="12" fill="#e8e8f0">{name}</text>'
            f'<text x="{x + 30}" y="216" font-family="{MONO}" font-size="9" fill="{FAINT}">{counts[name]}/{n_repos} repos</text>'
        )
    seq = "".join(chips)
    marquee = (
        f'<g mask="url(#mq-d)"><g>'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="0 0;{-7 * v} 0;{stop} 0;{stop} 0;{stop - v} 0;{-span} 0" '
        f'keyTimes="0;{7 / T:.5f};{k8:.5f};{k345:.5f};{35.5 / T:.5f};1" '
        f'calcMode="spline" keySplines="0 0 1 1;0.33 0.33 0.66 1;0 0 1 1;0.33 0 0.66 0.66;0 0 1 1" '
        f'dur="{T}s" repeatCount="indefinite"/>'
        f'<g><animate attributeName="opacity" values="1;1;0;0;1;1" keyTimes="{kswap}" '
        f'dur="{T}s" repeatCount="indefinite"/>{seq}<g transform="translate({span} 0)">{seq}</g></g></g></g>'
    )

    # closed right-angled loop on the 24px grid, clear of the language block;
    # the held row sits on the loop's bottom segment so assembly happens mid-route
    route = [(962, 146), (962, 2), (2, 2), (2, 170), (290, 170), (290, 146)]
    st = 20 / 192
    q = 0.6 / n
    snake = []
    for i, (name, slug, color) in enumerate(TOOLS):
        lx, ly = swap[i], 186
        tx, ty = 500 + (n - 1) * 10 - 20 * i, 146
        a, b = 8 + q * i, 9.0
        c, d = 32.5 + q * i, 34.5
        kti = f"0;{a / T:.5f};{b / T:.5f};{c / T:.5f};{d / T:.5f};1"
        ktl = f"0;{a / T:.5f};{(a + 0.4) / T:.5f};{34.1 / T:.5f};{d / T:.5f};1"
        ktc = f"0;{b / T:.5f};{(b + 0.25) / T:.5f};{c / T:.5f};{(c + 0.25) / T:.5f};1"
        pts = [(0, 0)] + [(x - tx, y - ty) for x, y in route] + [(0, 0)]
        path = "M" + " L".join(f"{x} {y}" for x, y in pts) + " Z"
        snake.append(
            f'<g><animateTransform attributeName="transform" type="translate" '
            f'values="{lx} {ly};{lx} {ly};{tx} {ty};{tx} {ty};{lx} {ly};{lx} {ly}" '
            f'keyTimes="{kti}" calcMode="spline" keySplines="{spl}" dur="{T}s" repeatCount="indefinite"/>'
            f'<animateMotion id="orb-d-{i}" dur="11.75s" repeatCount="2" '
            f'begin="{b:.3f}s; orb-d-{i}.end+{T - 23.5:.3f}s" path="{path}"/>'
            f'<rect x="-1" y="-1" width="22" height="22" rx="4" fill="#16203c" stroke="#2a3758" stroke-width=".8" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{ktc}" dur="{T}s" repeatCount="indefinite"/></rect>'
            f'<g transform="scale(0.8333)">{icon_at(slug, color)}</g>'
            f'<text x="30" y="14" font-family="{MONO}" font-size="12" fill="#e8e8f0">{name}'
            f'<animate attributeName="opacity" values="1;1;0;0;1;1" keyTimes="{ktl}" '
            f'dur="{T}s" repeatCount="indefinite"/></text>'
            f'<text x="30" y="30" font-family="{MONO}" font-size="9" fill="{FAINT}">{counts[name]}/{n_repos} repos'
            f'<animate attributeName="opacity" values="1;1;0;0;1;1" keyTimes="{ktl}" '
            f'dur="{T}s" repeatCount="indefinite"/></text></g>'
        )
    snake_svg = (
        f'<g><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kswap}" '
        f'dur="{T}s" repeatCount="indefinite"/>' + "".join(snake) + '</g>'
    )
    return grid + marquee + snake_svg


def main():
    q = """query($u:String!){user(login:$u){repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
      nodes{name defaultBranchRef{name} languages(first:10){edges{size node{name color}}}}}}}"""
    repos = graphql(q, {"u": USER})["user"]["repositories"]["nodes"]
    langs = languages(repos)
    counts = detect(repos)
    print("LANGUAGES:", [(n, round(s * 100, 1)) for n, s, _ in langs])
    print("TOOLS:", counts, "of", len(repos), "repos")

    inner = (
        f'<rect width="{W}" height="{H}" fill="url(#night-d)"/>'
        f'<text x="44" y="36" font-family="{MONO}" font-size="10" fill="{FAINT}" letter-spacing="1.2">LANGUAGES · SHARE OF CODE BYTES</text>'
        + bars(langs) + band(counts, len(repos))
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">'
        f'<defs>'
        f'<clipPath id="frame-d"><rect width="{W}" height="{H}" rx="20"/></clipPath>'
        f'<linearGradient id="night-d" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#03050b"/><stop offset=".7" stop-color="#0a1226"/><stop offset="1" stop-color="#141c38"/></linearGradient>'
        f'<linearGradient id="fade-d" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".06" stop-color="#fff"/>'
        f'<stop offset=".94" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="mq-d"><rect width="{W}" height="{H}" fill="url(#fade-d)"/></mask>'
        f'</defs><g clip-path="url(#frame-d)">{inner}</g>'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="#fff" stroke-opacity=".08"/></svg>\n'
    )
    (ASSETS / "stack.svg").write_text(svg)
    print(f"assets/stack.svg {len(svg) / 1024:.1f} KB")


if __name__ == "__main__":
    main()