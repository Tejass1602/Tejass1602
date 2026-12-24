"""Render the profile terminal and contribution city from local contribution data.

The isometric day-cell projection, height mapping, window placement and skyline
composition are adapted from tools/profile/render.py in
https://github.com/georgekobaidze/georgekobaidze (MIT License).
Copyright (c) 2026 Giorgi Kobaidze. See THIRD_PARTY_LICENSES for the license.
The palette, frame, labels, data adapter and layout here are original to this repo.
"""

import base64
import hashlib
import html
import json
import math
import random
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "contributions.json"
ASSETS = ROOT / "assets"
WIDTH = 880
LEFT, RIGHT = 16, 864
BG = "#10091b"
GRID = "#c6a0f2"
PINK = "#ff8aca"
LAVENDER = "#c5a4ff"
TEXT = "#f3eafa"
MUTED = "#b5a3ca"


def esc(value):
    return html.escape(str(value), quote=True)


def frame_svg(height, body, title, desc, top=False, bottom=False, defs="", style=""):
    """Common full-width slice. SVG heights are grid multiples for alignment."""
    assert height % 40 == 0
    y0 = 16 if top else 0
    y1 = height - 16 if bottom else height
    frame = f"M{LEFT} {y0}V{y1}M{RIGHT} {y0}V{y1}"
    if top:
        frame += f"M{LEFT} {y0}H{RIGHT}"
    if bottom:
        frame += f"M{LEFT} {y1}H{RIGHT}"
    corners = ""
    if top:
        corners += f'M{LEFT-7} 34V9H{LEFT+18} M{RIGHT-18} 9H{RIGHT+7}V34 '
    if bottom:
        corners += f'M{LEFT-7} {y1-18}V{y1+7}H{LEFT+18} M{RIGHT-18} {y1+7}H{RIGHT+7}V{y1-18}'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title desc">
<title id="title">{esc(title)}</title><desc id="desc">{esc(desc)}</desc>
<style>text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}{style}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{GRID}" stroke-opacity=".075"/></pattern>
<filter id="glow" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="5"/></filter>{defs}</defs>
<rect x="{LEFT}" y="{y0}" width="{RIGHT-LEFT}" height="{y1-y0}" fill="{BG}"/><rect x="{LEFT}" y="{y0}" width="{RIGHT-LEFT}" height="{y1-y0}" fill="url(#grid)"/>
{body}<path d="{frame}" fill="none" stroke="{LAVENDER}" stroke-opacity=".92" stroke-width="1.35"/><path d="{corners}" fill="none" stroke="{PINK}" stroke-width="2.3"/>
</svg>'''


def render_terminal():
    portrait_path = ASSETS / "asciify(1).png"
    portrait = base64.b64encode(portrait_path.read_bytes()).decode("ascii")
    bio = [
        ("I'm Tejas, third-year ECE at BITS Goa.", TEXT),
        ("Usually figuring out how things work:", LAVENDER),
        ("circuits, embedded systems, GPU/CUDA.", LAVENDER),
        ("Off-clock: sketches, anime, and manga.", MUTED),
    ]
    about = "".join(f'<text x="474" y="{128+i*34}" font-size="14" fill="{color}"><tspan fill="{PINK}">›</tspan> {esc(line)}</text>' for i, (line, color) in enumerate(bio))
    body = f'''<rect x="16" y="16" width="848" height="38" fill="#1a1128"/>
<path d="M16 54H864" stroke="#5a426f"/><circle cx="38" cy="35" r="5" fill="#ef789e"/><circle cx="56" cy="35" r="5" fill="#c9a4e8"/><circle cx="74" cy="35" r="5" fill="#8f82ba"/>
<text x="440" y="39" text-anchor="middle" font-size="12" letter-spacing="1" fill="{MUTED}">PROFILE TERMINAL  /  IDENTITY CONSOLE</text>
<text x="56" y="86" font-size="14" fill="{MUTED}"><tspan fill="{PINK}">$</tspan> whoami --ascii</text>
<image x="73" y="100" width="320" height="233" href="data:image/png;base64,{portrait}" preserveAspectRatio="xMidYMid meet"><title>ASCII portrait supplied by Tejas</title></image>
<text x="56" y="366" font-size="11" letter-spacing="2" fill="{MUTED}">TEJAS // ASCII RENDER</text>
<path d="M450 82V332" stroke="{LAVENDER}" stroke-opacity=".25"/>
<text x="474" y="92" font-size="12" letter-spacing="2" fill="{PINK}">ABOUT ME</text>{about}
<a href="https://portfolio-beige-gamma-8rodgnc9ba.vercel.app"><text x="810" y="366" text-anchor="end" font-size="12" fill="{LAVENDER}">portfolio ↗</text><title>Tejas’s portfolio on Vercel</title></a>'''
    svg = frame_svg(400, body, "Tejas · whoami", "Tejas, a third-year ECE student at BITS Pilani, Goa. Interests include circuits, embedded systems, GPU architecture and CUDA. Outside coursework: sketching, anime, manga, and light novels. Visit the portfolio at portfolio-beige-gamma-8rodgnc9ba.vercel.app.")
    (ASSETS / "whoami.svg").write_text(svg + "\n", encoding="utf-8")


def _point(x, y):
    return f"{x:.1f},{y:.1f}"


def _thresholds(counts):
    active = sorted(n for n in counts if n > 0)
    if not active:
        return [1, 1, 1]
    return [active[min(len(active)-1, int(len(active)*q))] for q in (.25, .5, .75)]


def _window(face_a, face_b, u, v):
    pts = [(face_a[0] + (face_b[0]-face_a[0])*s, face_a[1] + (face_b[1]-face_a[1])*s - up)
           for s, up in ((u, v), (u+.27, v), (u+.27, v+3.5), (u, v+3.5))]
    return "M" + "L".join(_point(*p) for p in pts) + "Z"


def render_city(payload):
    days = [(date.fromisoformat(row["date"]), int(row["count"])) for row in payload["days"]]
    if not days:
        raise ValueError("contribution data has no days")
    counts = [count for _, count in days]
    peak = max(counts, default=0)
    total = sum(counts)
    active = sum(count > 0 for count in counts)
    busiest_day, busiest_count = max(days, key=lambda item: item[1])
    thresholds = _thresholds(counts)
    seed = hashlib.sha256(json.dumps(payload["days"], sort_keys=True).encode()).hexdigest()
    rng = random.Random(seed)
    cells = []
    origin = days[0][0]
    for day, count in days:
        offset = (day-origin).days
        cells.append((offset//7, (day.weekday()+1)%7, day.isoformat(), count))
    cells.sort(key=lambda cell: (cell[0]+cell[1], cell[0]))
    tiles = []
    tile_w, tile_h, max_height = 23, 11.5, 116
    ox, oy = 165, 276
    roofs = ["#392452", "#523575", "#704d9a", "#966cc4"]
    for week, dow, iso, count in cells:
        cx = ox + (week-dow)*tile_w/2
        cy = oy + (week+dow)*tile_h/2
        left, right = (cx-tile_w/2, cy), (cx+tile_w/2, cy)
        top, bottom = (cx, cy-tile_h/2), (cx, cy+tile_h/2)
        title = f"{iso}: {count} contribution" + ("s" if count != 1 else "")
        if count == 0:
            tiles.append(f'<path d="M{_point(*top)}L{_point(*right)}L{_point(*bottom)}L{_point(*left)}Z" fill="#30243f" stroke="#1b1225" stroke-width=".7"><title>{esc(title)}</title></path>')
            continue
        height = 17 + (max_height-17)*math.sqrt(count/max(1, peak))
        level = sum(count > threshold for threshold in thresholds)
        moved = [(x, y-height) for x, y in (top, right, bottom, left)]
        roof_top, roof_right, roof_bottom, roof_left = moved
        tiles.append(f'<path d="M{_point(*left)}L{_point(*bottom)}L{_point(*roof_bottom)}L{_point(*roof_left)}Z" fill="#21172f"/><path d="M{_point(*bottom)}L{_point(*right)}L{_point(*roof_right)}L{_point(*roof_bottom)}Z" fill="#171020"/><path d="M{_point(*roof_top)}L{_point(*roof_right)}L{_point(*roof_bottom)}L{_point(*roof_left)}Z" fill="{roofs[level]}" stroke="#8c70b4" stroke-opacity=".22" stroke-width=".5"/><title>{esc(title)}</title>')
        lit_left, lit_right, dark = [], [], []
        for face, (a, b) in (("left", (left, bottom)), ("right", (bottom, right))):
            for row in range(max(1, int((height-7)//8))):
                vertical = 5 + row*8
                for u in (.18, .58):
                    path = _window(a, b, u, vertical)
                    if rng.random() < .68:
                        (lit_left if face == "left" else lit_right).append(path)
                    elif rng.random() < .52:
                        dark.append(path)
        if dark:
            tiles.append(f'<path d="{"".join(dark)}" fill="#24182f"/>')
        if lit_left:
            tiles.append(f'<path d="{"".join(lit_left)}" fill="#f4a7d4"/>')
        if lit_right:
            tiles.append(f'<path d="{"".join(lit_right)}" fill="#c6a9ff"/>')
    stars = []
    for i in range(52):
        x, y = 475+rng.random()*330, 110+rng.random()*145
        if x > 720 and y < 190:
            continue
        stars.append(f'<circle class="s{i%4}" cx="{x:.1f}" cy="{y:.1f}" r="{(.6,.8,1.05)[i%3]}" fill="#e7ddfa" opacity="{.35+rng.random()*.45:.2f}"/>')
    stats = f'''<text x="56" y="91" font-size="13" fill="{MUTED}"><tspan fill="{PINK}">$</tspan> ./city --full-range  <tspan fill="#6d607e"># one tile per date</tspan></text>
<text x="56" y="126" font-size="12" fill="{MUTED}" letter-spacing="1">CONTRIBUTION TRACE</text>
<text x="56" y="155" font-size="20" fill="{TEXT}" font-weight="700">{total:,}<tspan font-size="12" fill="{MUTED}" font-weight="400">  contributions</tspan></text>
<text x="56" y="178" font-size="12" fill="{MUTED}">{active} active days  ·  peak {busiest_count} on {busiest_day.strftime('%b')} {busiest_day.day}</text>'''
    moon = f'<circle cx="790" cy="151" r="45" fill="url(#moonGlow)"/><circle cx="790" cy="151" r="15" fill="#e7ddfa"/><circle cx="797" cy="145" r="13" fill="{BG}"/>'
    body = f'''<text x="56" y="41" font-size="17" font-weight="700" fill="{TEXT}"><tspan fill="{PINK}">~/</tspan> contribution-city</text><text x="824" y="40" text-anchor="end" font-size="11" letter-spacing="2" fill="{MUTED}">// 03 · ACTIVITY MAP</text>
<path d="M56 57H824" stroke="{LAVENDER}" stroke-opacity=".28"/>{stats}<g>{"".join(stars)}</g>{moon}<g>{"".join(tiles)}</g>
<text x="56" y="655" font-size="11" fill="{MUTED}">quiet</text><path d="M98 651h15" stroke="#30243f" stroke-width="9"/><path d="M118 651h15" stroke="#392452" stroke-width="9"/><path d="M138 651h15" stroke="#523575" stroke-width="9"/><path d="M158 651h15" stroke="#704d9a" stroke-width="9"/><path d="M178 651h15" stroke="#966cc4" stroke-width="9"/><text x="204" y="655" font-size="11" fill="{MUTED}">more activity</text>
<text x="824" y="655" text-anchor="end" font-size="11" fill="{MUTED}">{esc(payload['range']['from'])} — {esc(payload['range']['to'])}</text>'''
    css = "@keyframes twinkle{50%{opacity:.18}}.s0,.s3{animation:twinkle 3.7s ease-in-out infinite}.s3{animation-delay:1.4s}"
    defs = '<radialGradient id="moonGlow"><stop offset="0" stop-color="#cbbaff" stop-opacity=".2"/><stop offset="1" stop-color="#cbbaff" stop-opacity="0"/></radialGradient>'
    desc = f"Isometric contribution city with one day tile for each date from {payload['range']['from']} to {payload['range']['to']}. {total} contributions on {active} active days; tallest building represents {busiest_count} contributions on {busiest_day.isoformat()}."
    svg = frame_svg(680, body, "Contribution city", desc, bottom=True, defs=defs, style=css)
    (ASSETS / "contribution-city.svg").write_text(svg + "\n", encoding="utf-8")


def main():
    payload = json.loads(DATA.read_text(encoding="utf-8"))
    days = payload.get("days", [])
    if not days:
        raise SystemExit("data/contributions.json has no contribution days")
    parsed = [date.fromisoformat(day["date"]) for day in days]
    if parsed != sorted(parsed) or len(set(parsed)) != len(parsed):
        raise SystemExit("contribution dates must be unique and sorted")
    if any((later-earlier).days != 1 for earlier, later in zip(parsed, parsed[1:])):
        raise SystemExit("contribution history must contain every day in its date range")
    render_terminal()
    render_city(payload)
    print(f"wrote assets/whoami.svg and assets/contribution-city.svg ({len(days)} mapped days, {sum(int(d['count']) for d in days)} contributions)")


if __name__ == "__main__":
    main()
