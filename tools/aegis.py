"""AEGIS drawing kit for the profile README.

Every asset is a self-contained SVG: colours are fixed, and the monospace font is
embedded as a per-file subset (only the glyphs that file uses), so the README
renders identically on every machine without calling any external service.
"""
import base64
import html
import io
import os
import re

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")

C = dict(
    bg="#09090a", surface="#121211", surface2="#191816",
    border="#272522", border2="#3a362f",
    text="#e6e3dc", muted="#8c887e", dim="#5a564d",
    accent="#e8711f", accent_soft="#5c3010",
    crit="#e4493f", med="#d4a62e", low="#4a90b8",
    green="#4a9d6e", teal="#3f9d92", blue="#4a90b8",
)

FONT = "'AEGIS Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
CW = 0.6  # JetBrains Mono advance width, in em


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def tw(s: str, size: float, ls: float = 0) -> float:
    """Rendered width of a mono string at `size` px with letter-spacing `ls`."""
    return len(s) * (CW * size + ls)


def text(x, y, s, size=14, fill=None, weight=400, anchor="start", ls=0, extra=""):
    fill = fill or C["text"]
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    w = ' font-weight="700"' if weight >= 600 else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"'
            f'{w}{a}{l} {extra}>{esc(s)}</text>')


def wrap(s: str, width: int) -> list:
    out, line = [], ""
    for word in s.split():
        if line and len(line) + 1 + len(word) > width:
            out.append(line)
            line = word
        else:
            line = f"{line} {word}" if line else word
    if line:
        out.append(line)
    return out


def _font_face(chars: str, weight: int) -> str:
    src = os.path.join(HERE, "fonts", "jbm-bold.ttf" if weight >= 600 else "jbm-regular.ttf")
    opts = subset.Options()
    opts.flavor = "woff"
    opts.layout_features = []
    opts.hinting = False
    opts.name_IDs = []
    opts.notdef_outline = True
    font = TTFont(src)
    sub = subset.Subsetter(opts)
    sub.populate(text=chars + " ")
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return (f"@font-face{{font-family:'AEGIS Mono';font-weight:{weight};"
            f"src:url(data:font/woff;base64,{data}) format('woff');}}")


def document(w: int, h: int, body: str, title: str, css: str = "", bg=True) -> str:
    """Wrap a body in an <svg>, embedding only the glyphs the body actually uses."""
    texts = re.findall(r"<text[^>]*>(.*?)</text>", body, flags=re.S)
    regular = "".join(html.unescape(t) for t in re.findall(
        r'<text(?![^>]*font-weight="700")[^>]*>(.*?)</text>', body, flags=re.S))
    bold = "".join(html.unescape(t) for t in re.findall(
        r'<text[^>]*font-weight="700"[^>]*>(.*?)</text>', body, flags=re.S))
    faces = ""
    if regular or not texts:
        faces += _font_face("".join(sorted(set(regular))) or "A", 400)
    if bold:
        faces += _font_face("".join(sorted(set(bold))), 700)
    back = f'<rect width="{w}" height="{h}" fill="{C["bg"]}"/>' if bg else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title>"
        f"<style>{faces}text{{font-family:{FONT};}}{css}</style>"
        f"{back}{body}</svg>"
    )


def save(name: str, svg: str) -> None:
    os.makedirs(ASSETS, exist_ok=True)
    with open(os.path.join(ASSETS, name), "w", encoding="utf-8") as fh:
        fh.write(svg)
    print(f"  {name:<28} {len(svg) / 1024:6.1f} KB")


def grid(w, h, step=32, pid="g"):
    return (
        f'<defs><pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<path d="M{step} 0H0V{step}" fill="none" stroke="#ffffff" stroke-opacity="0.028"/>'
        f"</pattern></defs>"
        f'<rect width="{w}" height="{h}" fill="url(#{pid})"/>'
    )


def ticks(x0, x1, y, every=16, h=4):
    """A ruler line with minor ticks, used as a structural divider."""
    out = [f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{C["border2"]}"/>']
    x = x0
    i = 0
    while x <= x1:
        hh = h * 2 if i % 8 == 0 else h
        out.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y - hh}" stroke="{C["border2"]}"/>')
        x += every
        i += 1
    return "".join(out)
