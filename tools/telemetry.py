#!/usr/bin/env python3
"""Draw assets/telemetry.svg from public GitHub data.

Runs daily in .github/workflows/telemetry.yml with the workflow's built-in
GITHUB_TOKEN: nothing to create, store or rotate. If the API call fails for any
reason, the previous SVG is kept and the script exits 0, so the profile never
shows a broken image.
"""
import datetime as dt
import json
import os
import sys
import urllib.request

from aegis import C, document, save, text, tw

LOGIN = "Dev-Lahrani"
W, M = 1280, 48

QUERY = """
query($login:String!){
  user(login:$login){
    followers{ totalCount }
    contributionsCollection{
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      restrictedContributionsCount
      contributionCalendar{
        totalContributions
        weeks{ contributionDays{ date contributionCount weekday } }
      }
    }
    repositories(ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC, first:100){
      totalCount
      nodes{ stargazerCount
        languages(first:12, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name } } } }
    }
  }
}"""

IGNORE = {"HTML", "CSS", "Dockerfile", "Makefile", "Jupyter Notebook", "TeX", "SCSS"}
LANG_COLS = [C["accent"], C["teal"], C["blue"], C["med"], C["green"], C["crit"], C["muted"]]


def fetch(token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-telemetry"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if payload.get("errors"):
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]


def level(n: int, hi: int) -> str:
    if n == 0:
        return C["surface2"]
    q = n / max(hi, 1)
    if q < 0.25:
        return "#3d220e"
    if q < 0.5:
        return "#6e3a14"
    if q < 0.75:
        return "#a85419"
    return C["accent"]


def draw(u: dict) -> str:
    H = 330
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"][-53:]
    repos = u["repositories"]
    stars = sum(n["stargazerCount"] for n in repos["nodes"])
    langs = {}
    for n in repos["nodes"]:
        for e in n["languages"]["edges"]:
            name = e["node"]["name"]
            if name not in IGNORE:
                langs[name] = langs.get(name, 0) + e["size"]
    top = sorted(langs.items(), key=lambda kv: -kv[1])
    total_b = sum(v for _, v in top) or 1
    if len(top) > 6:
        top = top[:6] + [("Other", sum(v for _, v in top[6:]))]

    b = [f'<rect x="{M}" y="8" width="{W - 2 * M}" height="{H - 16}" fill="{C["surface"]}" stroke="{C["border"]}"/>']
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    b.append(f'<circle cx="{M + 30}" cy="39" r="4" fill="{C["green"]}"/>')
    b.append(text(M + 44, 44, "LIVE · PUBLIC GITHUB DATA", 12, C["text"], weight=700, ls=2))
    b.append(text(W - M - 28, 44, f"LAST SYNC {now}", 11, C["dim"], anchor="end", ls=1.5))

    # contribution heatmap, last 53 weeks
    cell, gap = 13, 3
    hx, hy = M + 28, 92
    days = [d for w in weeks for d in w["contributionDays"]]
    hi = sorted(d["contributionCount"] for d in days)[int(len(days) * 0.95)] if days else 1
    last_month, last_wi = None, -9
    for wi, w in enumerate(weeks):
        for d in w["contributionDays"]:
            x = hx + wi * (cell + gap)
            y = hy + d["weekday"] * (cell + gap)
            b.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{level(d["contributionCount"], hi)}"/>')
        first = w["contributionDays"][0]["date"]
        mon = dt.date.fromisoformat(first).strftime("%b").upper()
        if mon != last_month:
            if wi - last_wi >= 3:
                b.append(text(hx + wi * (cell + gap), hy - 10, mon, 10, C["dim"], ls=1))
                last_wi = wi
            last_month = mon
    hw = len(weeks) * (cell + gap)
    ly = hy + 7 * (cell + gap) + 18
    b.append(text(hx, ly, "LESS", 10, C["dim"], ls=1))
    for i, col in enumerate([C["surface2"], "#3d220e", "#6e3a14", "#a85419", C["accent"]]):
        b.append(f'<rect x="{hx + 40 + i * 16}" y="{ly - 10}" width="12" height="12" fill="{col}"/>')
    b.append(text(hx + 128, ly, "MORE", 10, C["dim"], ls=1))

    # stat column
    sx = hx + hw + 36
    tiles = [
        (f'{cal["totalContributions"]:,}', "CONTRIBUTIONS · 12 MO"),
        (f'{cc["totalCommitContributions"]:,}', "COMMITS · 12 MO"),
        (f'{repos["totalCount"]}', "PUBLIC REPOSITORIES"),
        (f"{stars}", "STARS EARNED"),
    ]
    ty = 92
    for val, lab in tiles:
        b.append(f'<rect x="{sx}" y="{ty - 4}" width="2" height="34" fill="{C["accent"]}"/>')
        b.append(text(sx + 14, ty + 16, val, 22, C["accent"], weight=700))
        b.append(text(sx + 14, ty + 30, lab, 9.5, C["muted"], ls=1.2))
        ty += 44

    # language bar
    by = 268
    bw = W - 2 * M - 56
    b.append(text(hx, by - 14, "LANGUAGES BY BYTES · PUBLIC REPOS", 10, C["dim"], ls=1.5))
    x = hx
    lx = hx
    for i, (name, v) in enumerate(top):
        seg = bw * v / total_b
        col = LANG_COLS[i % len(LANG_COLS)]
        b.append(f'<rect x="{x:.1f}" y="{by}" width="{max(seg - 2, 1):.1f}" height="8" fill="{col}"/>')
        x += seg
        lab = f"{name} {100 * v / total_b:.1f}%"
        b.append(f'<rect x="{lx}" y="{by + 22}" width="8" height="8" fill="{col}"/>')
        b.append(text(lx + 14, by + 30, lab, 11, C["muted"]))
        lx += tw(lab, 11) + 40
    return document(W, H, "".join(b),
                    f'GitHub telemetry: {cal["totalContributions"]} contributions in the last year, '
                    f'{repos["totalCount"]} public repositories, {stars} stars.')


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("GITHUB_TOKEN not set; keeping existing telemetry.svg")
        return 0
    try:
        save("telemetry.svg", draw(fetch(token)))
    except Exception as exc:  # never break the profile over a flaky API
        print(f"telemetry skipped: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
