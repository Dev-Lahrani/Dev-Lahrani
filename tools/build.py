#!/usr/bin/env python3
"""Build the static SVG panels for the profile README.

Run:  python3 tools/build.py          (needs: pip install fonttools)
Every number drawn here is a verified fact; edit DATA below, then rebuild.
The live panel (assets/telemetry.svg) is drawn separately by tools/telemetry.py.
"""
import math

from aegis import C, document, esc, grid, save, text, ticks, tw, wrap

W = 1280
M = 48  # outer margin

# --------------------------------------------------------------------------- data

STATS = [
    ("91", "FLAGS · CSCTF 2026", "solved in a single event"),
    ("82", "PUBLIC WRITE-UPS", "every one flag-verified"),
    ("16+", "PICOCTF FLAGS", "6 step-by-step write-ups"),
    ("45", "CREDENTIALS", "archive: devlahrani.me"),
    ("#2", "HACKTOVATE '26", "1st runner-up, 24h build"),
    ("8.71", "CGPA", "B.Tech CE, VIT Pune"),
]

PROJECTS = [
    dict(slug="thor", id="P/01", name="THOR", status=("LIVE", C["green"]),
         desc="Key-free cyber threat-intelligence dashboard: a live map of actively "
              "exploited CVEs (CISA KEV), botnet C2, phishing and breaches. Runs "
              "entirely client-side.",
         stack=["React 19", "TypeScript", "CISA KEV", "Threat intel"],
         foot="github.com/Dev-Lahrani/Thor", meta="★ 3"),
    dict(slug="threshold", id="P/02", name="THRESHOLD EDITOR", status=("PAPER · ICDAM-2026", C["accent"]),
         desc="Real-time collaborative editor where an edit lands only when a quorum "
              "co-signs it: threshold signatures over WebSockets. No single client "
              "can forge a change.",
         stack=["TypeScript", "Node.js", "WebSockets", "Threshold sigs"],
         foot="devlahrani.me", meta="research"),
    dict(slug="veli", id="P/03", name="VELI-CHAT", status=("SHIPPED", C["teal"]),
         desc="Two-party, end-to-end encrypted, serverless terminal chat over Tor "
              "hidden services. Zero persistence: nothing stored, nothing logged.",
         stack=["TypeScript", "Tor", "E2EE", "Terminal"],
         foot="github.com/Dev-Lahrani/Veli-Chat", meta="no server"),
    dict(slug="eviltwin", id="P/04", name="EVIL-TWIN DETECTOR", status=("SHIPPED", C["teal"]),
         desc="Deterministic Wi-Fi evil-twin detector for Raspberry Pi and Linux: an "
              "explainable rule engine and RF fingerprinting over live 802.11 data, "
              "with a local dashboard.",
         stack=["Python", "802.11", "RF fingerprinting", "Raspberry Pi"],
         foot="github.com/Dev-Lahrani/Evil-Twin_Wifi-Detection", meta="★ 2"),
    dict(slug="suraksha", id="P/05", name="SURAKSHA", status=("BUILD", C["med"]),
         desc="Agentic multi-hazard early-warning assistant for Indian districts: heat, "
              "flood and air-quality risk scored against climatology, with "
              "multilingual, cited advisories.",
         stack=["Python", "LLM agents", "Climatology", "Docker"],
         foot="github.com/Dev-Lahrani/Suraksha", meta="agentic"),
    dict(slug="hyprzones", id="P/06", name="HYPR-ZONES", status=("SHIPPED", C["teal"]),
         desc="Plasma-style custom tiling zones for Hyprland: draw a layout, then "
              "Super+drag with Shift to snap any window into a zone.",
         stack=["Python", "Lua", "Hyprland", "MIT"],
         foot="github.com/Dev-Lahrani/hypr-zones", meta="MIT"),
]

CTF_CATS = [("Forensics", 19), ("Web", 16), ("Misc", 11), ("Reverse eng.", 10),
            ("Crypto", 8), ("Network", 6), ("Pwn", 5), ("OSINT", 4),
            ("ML", 1), ("Mobile", 1), ("Intro", 1)]

CTF_HITS = [
    ("LANDFALL", "887", "JSON parser differential + Ed25519 malleability"),
    ("STEPPER", "871", "working syscall built from filtered input bytes"),
    ("GHOST BANK", "571", "reverse engineering, top-scoring RE solve"),
    ("LAST COMMIT", "386", "forensic pipeline rebuilt from a WAL log"),
    ("WARDEN", "342", "Python jail escape via CPython's own internals"),
    ("KEYRING", "120", "JWT algorithm confusion, RS256 to HS256"),
]

LOADOUT = [
    ("OFFENSIVE", ["Burp Suite", "Kali Linux", "gdb", "jadx · Frida", "z3 · SageMath", "tshark"]),
    ("CRYPTO", ["threshold signatures", "ECDSA · Ed25519", "JWT · JOSE", "AES-GCM", "Tor hidden services"]),
    ("SYSTEMS", ["Linux", "Git", "Wireshark", "ESP32", "Raspberry Pi", "MQTT"]),
    ("BUILD", ["C++ · C", "Python", "TypeScript", "Bash · SQL", "Node.js · React", "Flask"]),
    ("LOADING", ["Rust", "pentesting", "detection engineering"]),
]

# --------------------------------------------------------------------------- hero


def hero():
    H = 400
    b = [grid(W, H, pid="hg"), f'<rect width="{W}" height="3" fill="{C["accent"]}"/>']

    # header strip
    b.append(text(M, 36, "DL//SEC  ·  OPERATOR DOSSIER", 12, C["muted"], ls=2))
    b.append(text(W - M, 36, "REV 05 · 2026-12 · CLEARANCE: PUBLIC", 12, C["dim"], anchor="end", ls=2))
    b.append(ticks(M, W - M, 54))

    # name + blinking block cursor
    b.append(text(M - 4, 146, "DEV LAHRANI", 76, C["text"], weight=700, ls=-1))
    cx = M - 4 + tw("DEV LAHRANI", 76, -1) + 12
    b.append(f'<rect class="blink" x="{cx:.0f}" y="92" width="30" height="58" fill="{C["accent"]}"/>')

    # discipline line, separators in accent
    parts = ["OFFENSIVE SECURITY", "APPLIED CRYPTOGRAPHY", "DETECTION ENGINEERING"]
    x = M
    for i, p in enumerate(parts):
        b.append(text(x, 190, p, 15, C["muted"], ls=1.5))
        x += tw(p, 15, 1.5)
        if i < len(parts) - 1:
            b.append(text(x + 10, 190, "/", 15, C["accent"]))
            x += 34

    # terminal
    ty = 222
    b.append(f'<rect x="{M}" y="{ty}" width="660" height="100" fill="{C["surface"]}" stroke="{C["border"]}"/>')
    b.append(f'<rect x="{M}" y="{ty}" width="3" height="100" fill="{C["accent"]}"/>')
    b.append(text(M + 20, ty + 30, "$", 15, C["accent"], weight=700))
    b.append(text(M + 40, ty + 30, "whoami --brief", 15, C["text"]))
    line = "I build software that assumes the network is hostile."
    n = len(line)
    step = CWPX = 9.0
    vals = ";".join(str(int(i * step)) for i in range(n + 1))
    hold = ";".join([str(int(n * step))] * 18)
    allv = f"{vals};{hold};0"
    k = len(allv.split(";"))
    keytimes = ";".join(f"{i / (k - 1):.4f}" for i in range(k))
    b.append(
        f'<clipPath id="type"><rect x="{M + 40}" y="{ty + 44}" width="0" height="26">'
        f'<animate attributeName="width" values="{allv}" keyTimes="{keytimes}" '
        f'dur="9s" calcMode="discrete" repeatCount="indefinite"/></rect></clipPath>'
    )
    b.append(text(M + 20, ty + 62, ">", 15, C["dim"]))
    b.append(f'<g clip-path="url(#type)">{text(M + 40, ty + 62, line, 15, C["text"])}</g>')
    b.append(text(M + 20, ty + 88, "$", 15, C["accent"], weight=700))
    b.append(f'<rect class="blink" x="{M + 40}" y="{ty + 75}" width="9" height="17" fill="{C["muted"]}"/>')

    # threshold-signature figure: 5 parties, 3 sign, quorum verifies
    fx, fy, r = 1040, 196, 104
    nodes = []
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        nodes.append((fx + r * math.cos(a), fy + r * math.sin(a)))
    signers = {0: "s1", 2: "s2", 3: "s3"}
    b.append(f'<circle cx="{fx}" cy="{fy}" r="{r}" fill="none" stroke="{C["border"]}" stroke-dasharray="2 6"/>')
    for i, (nx, ny) in enumerate(nodes):
        cls = f' class="l{signers[i][1]}"' if i in signers else ""
        b.append(f'<line{cls} x1="{nx:.1f}" y1="{ny:.1f}" x2="{fx}" y2="{fy}" stroke="{C["border2"]}" stroke-dasharray="3 4"/>')
    for i, (nx, ny) in enumerate(nodes):
        cls = f' class="n{signers[i][1]}"' if i in signers else ""
        b.append(f'<rect{cls} x="{nx - 13:.1f}" y="{ny - 13:.1f}" width="26" height="26" fill="{C["surface2"]}" stroke="{C["border2"]}"/>')
        lab_y = ny + 4 if True else ny
        b.append(text(nx, lab_y + 1, f"P{i + 1}", 11, C["muted"], anchor="middle",
                      extra=f'class="t{signers[i][1]}"' if i in signers else ""))
    b.append(f'<rect class="core" x="{fx - 22}" y="{fy - 22}" width="44" height="44" fill="{C["surface"]}" stroke="{C["border2"]}"/>')
    b.append(text(fx, fy + 7, "σ", 20, C["muted"], weight=700, anchor="middle", extra='class="coret"'))
    b.append(text(fx, fy + r + 44, "3 OF 5 SIGNED · QUORUM MET · EDIT ACCEPTED", 11, C["green"],
                  anchor="middle", ls=1, extra='class="verdict"'))
    b.append(text(fx, fy - r - 22, "FIG.1  THRESHOLD SIGNATURE, t = 3", 11, C["dim"], anchor="middle", ls=1.5))

    # status bar
    b.append(f'<line x1="{M}" y1="352" x2="{W - M}" y2="352" stroke="{C["border"]}"/>')
    b.append(f'<circle class="pulse" cx="{M + 5}" cy="372" r="4" fill="{C["green"]}"/>')
    status = [("OPEN TO SECURITY INTERNSHIPS · SUMMER 2027", C["text"]),
              ("PUNE, IN · UTC+05:30", C["muted"]),
              ("B.TECH CE · VIT PUNE", C["muted"]),
              ("devlahrani.me", C["accent"])]
    x = M + 20
    for i, (s, col) in enumerate(status):
        b.append(text(x, 377, s, 12, col, ls=1.2))
        x += tw(s, 12, 1.2)
        if i < len(status) - 1:
            b.append(text(x + 12, 377, "//", 12, C["dim"]))
            x += 44

    T = 6
    def kf(name, start, prop_off, prop_on):
        s = start / T * 100
        return (f"@keyframes {name}{{0%,{max(s - 0.1, 0):.1f}%{{{prop_off}}}"
                f"{s:.1f}%,88%{{{prop_on}}}92%,100%{{{prop_off}}}}}")
    css = [
        "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}",
        ".blink{animation:blink 1.1s steps(1) infinite}",
        "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}",
        ".pulse{animation:pulse 2.4s ease-in-out infinite}",
    ]
    for idx, start in (("1", 0.7), ("2", 1.5), ("3", 2.3)):
        css.append(kf(f"n{idx}", start, f"fill:{C['surface2']};stroke:{C['border2']}",
                      f"fill:{C['accent']};stroke:{C['accent']}"))
        css.append(kf(f"t{idx}", start, f"fill:{C['muted']}", f"fill:{C['bg']}"))
        css.append(kf(f"l{idx}", start, f"stroke:{C['border2']}", f"stroke:{C['accent']}"))
        css.append(f".n{idx}{{animation:n{idx} {T}s infinite}}.t{idx}{{animation:t{idx} {T}s infinite}}"
                   f".l{idx}{{animation:l{idx} {T}s infinite}}")
    css.append(kf("core", 3.1, f"fill:{C['surface']};stroke:{C['border2']}",
                  f"fill:{C['surface']};stroke:{C['green']}"))
    css.append(kf("coret", 3.1, f"fill:{C['muted']}", f"fill:{C['green']}"))
    css.append(kf("verdict", 3.1, "opacity:0", "opacity:1"))
    css.append(f".core{{animation:core {T}s infinite}}.coret{{animation:coret {T}s infinite}}"
               f".verdict{{animation:verdict {T}s infinite}}")
    css.append("@media (prefers-reduced-motion:reduce){*{animation:none!important}}")

    save("hero.svg", document(W, H, "".join(b),
         "Dev Lahrani. Offensive security, applied cryptography, detection engineering. "
         "Open to security internships, summer 2027. Pune, India.", "".join(css)))


# --------------------------------------------------------------------------- pieces


def divider(num, title, note, name):
    H = 76
    b = [text(M, 46, f"§{num}", 14, C["accent"], weight=700, ls=1)]
    x = M + tw(f"§{num}", 14, 1) + 18
    b.append(text(x, 47, title, 22, C["text"], weight=700, ls=3))
    b.append(text(W - M, 47, note, 12, C["dim"], anchor="end", ls=1))
    b.append(f'<line x1="{M}" y1="64" x2="{W - M}" y2="64" stroke="{C["border"]}"/>')
    b.append(f'<rect x="{M}" y="63" width="96" height="2" fill="{C["accent"]}"/>')
    save(name, document(W, H, "".join(b), f"Section {num}: {title}"))


def button(label, name, w=236):
    H = 46
    b = [f'<rect x="0.5" y="0.5" width="{w - 1}" height="{H - 1}" fill="{C["surface"]}" stroke="{C["border2"]}"/>',
         f'<rect x="0" y="0" width="3" height="{H}" fill="{C["accent"]}"/>',
         text(20, 29, label, 13, C["text"], weight=700, ls=2),
         text(w - 18, 29, "↗", 15, C["accent"], anchor="end")]
    save(name, document(w, H, "".join(b), label, bg=False))


def stats():
    H = 176
    n = len(STATS)
    cw = (W - 2 * M - (n - 1)) / n
    b = [f'<rect x="{M}" y="16" width="{W - 2 * M}" height="{H - 32}" fill="{C["border"]}"/>']
    for i, (num, label, sub) in enumerate(STATS):
        x = M + i * (cw + 1)
        b.append(f'<rect x="{x:.1f}" y="17" width="{cw:.1f}" height="{H - 34}" fill="{C["surface"]}"/>')
        b.append(text(x + 20, 52, f"0{i + 1}", 10, C["dim"], ls=1))
        b.append(text(x + 20, 102, num, 46, C["accent"], weight=700, ls=-1))
        b.append(text(x + 20, 128, label, 11, C["text"], ls=1.2))
        b.append(text(x + 20, 146, sub, 11, C["dim"]))
    save("stats.svg", document(W, H, "".join(b),
         "Field record: " + "; ".join(f"{a} {b_}" for a, b_, _ in STATS)))


def card(p):
    w, H = 640, 250
    b = [f'<rect x="0.5" y="0.5" width="{w - 1}" height="{H - 1}" fill="{C["surface"]}" stroke="{C["border"]}"/>',
         f'<rect x="0" y="0" width="3" height="{H}" fill="{p["status"][1]}"/>']
    b.append(text(28, 38, p["id"], 12, C["dim"], ls=1.5))
    st, col = p["status"]
    sx = w - 28 - tw(st, 11, 1.2)
    b.append(f'<circle cx="{sx - 12:.1f}" cy="34" r="3.5" fill="{col}"/>')
    b.append(text(w - 28, 38, st, 11, col, anchor="end", ls=1.2))
    b.append(text(28, 78, p["name"], 26, C["text"], weight=700, ls=1))
    y = 110
    for ln in wrap(p["desc"], 66)[:3]:
        b.append(text(28, y, ln, 13.5, C["muted"]))
        y += 21
    x = 28
    for chip in p["stack"]:
        cw_ = tw(chip, 11, 0.5) + 20
        b.append(f'<rect x="{x}" y="180" width="{cw_:.1f}" height="24" fill="{C["surface2"]}" stroke="{C["border2"]}"/>')
        b.append(text(x + 10, 196, chip, 11, C["text"], ls=0.5))
        x += cw_ + 8
    b.append(f'<line x1="28" y1="222" x2="{w - 28}" y2="222" stroke="{C["border"]}"/>')
    b.append(text(28, 240, p["foot"], 11, C["dim"]))
    b.append(text(w - 28, 240, f'{p["meta"]}  ·  OPEN ↗', 11, C["accent"], anchor="end", ls=1))
    save(f"card-{p['slug']}.svg", document(w, H, "".join(b), f'{p["name"]}: {p["desc"]}', bg=False))


def ctf():
    H = 360
    b = [f'<rect x="{M}" y="8" width="{W - 2 * M}" height="{H - 16}" fill="{C["surface"]}" stroke="{C["border"]}"/>']
    # left: category breakdown
    lx = M + 28
    b.append(text(lx, 44, "CSCTF 2026 · OPERATION DAWN", 13, C["text"], weight=700, ls=2))
    b.append(text(lx, 64, "82 write-ups across 11 categories", 12, C["dim"]))
    mx = max(v for _, v in CTF_CATS)
    bw = 360
    y = 96
    for name, v in CTF_CATS:
        b.append(text(lx, y + 10, name.upper(), 11, C["muted"], ls=1))
        b.append(f'<rect x="{lx + 130}" y="{y}" width="{bw}" height="12" fill="{C["surface2"]}"/>')
        b.append(f'<rect x="{lx + 130}" y="{y}" width="{bw * v / mx:.1f}" height="12" fill="{C["accent"]}"/>')
        b.append(text(lx + 130 + bw + 14, y + 10, f"{v:>2}", 11, C["text"]))
        y += 22
    # divider
    dx = 640
    b.append(f'<line x1="{dx}" y1="32" x2="{dx}" y2="{H - 32}" stroke="{C["border"]}"/>')
    # right: signature solves
    rx = dx + 36
    b.append(text(rx, 44, "SIGNATURE SOLVES", 13, C["text"], weight=700, ls=2))
    b.append(text(W - M - 28, 44, "PTS", 11, C["dim"], anchor="end", ls=1.5))
    y = 84
    for name, pts, desc in CTF_HITS:
        b.append(f'<rect x="{rx}" y="{y - 11}" width="2" height="32" fill="{C["accent"]}"/>')
        b.append(text(rx + 14, y, name, 13, C["text"], weight=700, ls=1))
        b.append(text(W - M - 28, y, pts, 13, C["accent"], weight=700, anchor="end"))
        b.append(text(rx + 14, y + 18, desc, 11.5, C["muted"]))
        y += 44
    save("ctf.svg", document(W, H, "".join(b),
         "CSCTF 2026: 82 write-ups. " + ", ".join(f"{n} {v}" for n, v in CTF_CATS)))


def loadout():
    H = 232
    n = len(LOADOUT)
    cw = (W - 2 * M - (n - 1)) / n
    b = [f'<rect x="{M}" y="8" width="{W - 2 * M}" height="{H - 16}" fill="{C["border"]}"/>']
    for i, (head, items) in enumerate(LOADOUT):
        x = M + i * (cw + 1)
        b.append(f'<rect x="{x:.1f}" y="9" width="{cw:.1f}" height="{H - 18}" fill="{C["surface"]}"/>')
        b.append(text(x + 22, 42, f"{chr(65 + i)} /", 11, C["accent"], weight=700, ls=1))
        b.append(text(x + 52, 42, head, 13, C["text"], weight=700, ls=2.5))
        y = 74
        for it in items:
            b.append(text(x + 22, y, "›", 12, C["dim"]))
            b.append(text(x + 38, y, it, 12.5, C["muted"]))
            y += 19
    save("loadout.svg", document(W, H, "".join(b),
         "Loadout. " + " ".join(f"{h}: {', '.join(i)}." for h, i in LOADOUT)))


def footer():
    H = 132
    b = [ticks(M, W - M, 40),
         text(M, 78, "END OF DOSSIER", 13, C["text"], weight=700, ls=3),
         text(M, 102, "Every panel is a hand-built SVG. No third-party widgets, no stored tokens.", 12, C["dim"]),
         text(W - M, 78, "devlahrani.me", 13, C["accent"], anchor="end", ls=1),
         text(W - M, 102, "github.com/Dev-Lahrani  ·  linkedin.com/in/devlahrani", 12, C["dim"], anchor="end"),
         f'<rect x="0" y="{H - 3}" width="{W}" height="3" fill="{C["accent"]}"/>']
    save("footer.svg", document(W, H, "".join(b), "End of dossier. devlahrani.me"))


if __name__ == "__main__":
    print("building assets/")
    hero()
    for num, title, note, name in [
        ("01", "FIELD RECORD", "verified numbers only", "s01.svg"),
        ("02", "OPERATIONS", "selected builds · click a card", "s02.svg"),
        ("03", "OFFENSIVE LOG", "ctf · vulnerability research", "s03.svg"),
        ("04", "RESEARCH & RECOGNITION", "papers · awards · roles", "s04.svg"),
        ("05", "LOADOUT", "what I reach for", "s05.svg"),
        ("06", "LIVE TELEMETRY", "redrawn daily by github actions", "s06.svg"),
    ]:
        divider(num, title, note, name)
    for label, name in [("PORTFOLIO", "btn-portfolio.svg"), ("RÉSUMÉ PDF", "btn-resume.svg"),
                        ("LINKEDIN", "btn-linkedin.svg"), ("EMAIL", "btn-email.svg")]:
        button(label, name)
    stats()
    for p in PROJECTS:
        card(p)
    ctf()
    loadout()
    footer()
