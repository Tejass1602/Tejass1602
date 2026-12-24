"""Generate a self-contained Fastfetch-style terminal SVG."""

import base64
import os
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
WIDTH, HEIGHT = 860, 420

BG, BAR, STROKE = "#0d1117", "#161b22", "#30363d"
GREEN, CYAN, DIM = "#39d353", "#58a6ff", "#8b949e"
PURPLE, YELLOW = "#d2a8ff", "#e3b341"

FONT = 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace'

ROWS = [
    ("OS", "EndeavourOS (rolling)", GREEN),
    ("Host", "Lenovo IdeaPad Gaming 3 15ARH7", CYAN),
    ("Kernel", "Linux 7.3.6-arch1-1", GREEN),
    ("Shell", "fish 4.9.3", CYAN),
    ("Display", "1920x1080 @ 120Hz", GREEN),
    ("WM", "Hyprland 0.57.2 (Wayland)", CYAN),
    ("Terminal", "kitty 0.51.1", GREEN),
    ("CPU", "AMD Ryzen 5 7535HS (6C / 12T)", YELLOW),
    ("GPU", "NVIDIA GeForce RTX 3050 6GB Laptop", PURPLE),
    ("GPU", "AMD Radeon 660M", PURPLE),
]

SWATCHES = [
    "#161b22", "#e5534b", "#3fb950", "#d29922",
    "#58a6ff", "#bc8cff", "#39c5cf", "#c9d1d9",
]


def main():
    logo_path = ROOT / "assets" / "fastfetch-logo.png"
    if not logo_path.exists():
        raise SystemExit(f"Missing logo: {logo_path}")

    logo = base64.b64encode(logo_path.read_bytes()).decode("ascii")
    static = os.environ.get("STATIC") == "1"

    parts = [
        f'<rect width="{WIDTH}" height="{HEIGHT}" rx="11" fill="{BG}"/>',
        f'<path d="M11 0H849Q860 0 860 11V40H0V11Q0 0 11 0Z" fill="{BAR}"/>',
        f'<line x1="0" y1="40" x2="{WIDTH}" y2="40" stroke="{STROKE}"/>',
        '<circle cx="22" cy="20" r="6" fill="#ff5f56"/>',
        '<circle cx="44" cy="20" r="6" fill="#ffbd2e"/>',
        '<circle cx="66" cy="20" r="6" fill="#27c93f"/>',
        f'<text x="430" y="25" text-anchor="middle" font-size="12" fill="{DIM}">tejas@Bellion: ~</text>',
        f'<image x="28" y="82" width="280" height="204" href="data:image/png;base64,{logo}" preserveAspectRatio="xMidYMid meet"/>',
    ]

    x, y = 325, 85
    line_height = 25

    def add_text(value, xpos, ypos, color, delay, weight="400"):
        animation = "" if static else (
            f' class="reveal" style="animation-delay:{delay:.2f}s"'
        )
        parts.append(
            f'<text{animation} x="{xpos}" y="{ypos}" fill="{color}" '
            f'font-weight="{weight}">{escape(value)}</text>'
        )

    add_text("tejas@Bellion", x, y, GREEN, 0, "700")
    y += line_height
    add_text("----------------", x, y, DIM, 0.08)
    y += line_height + 5

    for index, (key, value, color) in enumerate(ROWS):
        delay = 0.18 + index * 0.09
        animation = "" if static else (
            f' class="reveal" style="animation-delay:{delay:.2f}s"'
        )
        parts.append(
            f'<text{animation} x="{x}" y="{y}" font-size="13.5">'
            f'<tspan fill="{CYAN}" font-weight="700">{escape(key + ":")}</tspan>'
            f'<tspan dx="9" fill="{color}">{escape(value)}</tspan>'
            '</text>'
        )
        y += line_height

    for index, color in enumerate(SWATCHES):
        animation = "" if static else (
            f' class="reveal" style="animation-delay:{1.25 + index * 0.05:.2f}s"'
        )
        parts.append(
            f'<rect{animation} x="{x + index * 25}" y="385" '
            f'width="19" height="12" rx="2" fill="{color}"/>'
        )

    style = "" if static else """
    <style>
      @keyframes reveal {
        from { opacity: 0; transform: translateY(5px); }
        to { opacity: 1; transform: translateY(0); }
      }
      .reveal { animation: reveal .38s ease-out both; }
      @media (prefers-reduced-motion: reduce) {
        .reveal { animation: none; }
      }
    </style>
    """

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" '
        f'height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'role="img" aria-label="Fastfetch system information">'
        f'{style}<g font-family="{FONT}" font-size="14">'
        f'{"".join(parts)}</g></svg>'
    )

    output = ROOT / "fastfetch.svg"
    output.write_text(svg, encoding="utf-8")
    print(f"Generated {output} ({WIDTH}x{HEIGHT})")


if __name__ == "__main__":
    main()
