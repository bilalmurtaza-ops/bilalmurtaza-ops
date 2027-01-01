"""Generate bespoke unified-grid pixel-art SVG banners (dark & light) + PNG previews.

Zero external dependencies: uses only Python stdlib (math, pathlib, struct, zlib).
Every visual element—dithered sky, moon/sun, hills, desk, laptop, steaming mug,
hardware board, desk lamp, and bitmap lettering—snaps to a single 150x44 logical
pixel grid scaled 6x to 900x264 with shape-rendering="crispEdges".
"""

from __future__ import annotations

import html
import math
import pathlib
import struct
import zlib

W = 150
H = 44
SCALE = 6

# Clean 5x7 pixel-bitmap font (lowercase-styled crisp glyphs)
FONT_5X7: dict[str, list[str]] = {
    "a": [
        ".....",
        ".....",
        ".###.",
        "...#.",
        ".###.",
        "#..#.",
        ".###.",
    ],
    "b": [
        "#....",
        "#....",
        "####.",
        "#...#",
        "#...#",
        "#...#",
        "####.",
    ],
    "i": [
        "..#..",
        ".....",
        ".##..",
        "..#..",
        "..#..",
        "..#..",
        ".###.",
    ],
    "l": [
        ".##..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
        ".###.",
    ],
    "m": [
        ".....",
        ".....",
        "##.##",
        "#.#.#",
        "#.#.#",
        "#...#",
        "#...#",
    ],
    "r": [
        ".....",
        ".....",
        "#.##.",
        "##..#",
        "#....",
        "#....",
        "#....",
    ],
    "t": [
        "..#..",
        "..#..",
        "####.",
        "..#..",
        "..#..",
        "..#.#",
        "...#.",
    ],
    "u": [
        ".....",
        ".....",
        "#...#",
        "#...#",
        "#...#",
        "#..##",
        ".##.#",
    ],
    "z": [
        ".....",
        ".....",
        "#####",
        "...#.",
        "..#..",
        ".#...",
        "#####",
    ],
    " ": [
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
        "...",
    ],
}

# Compact 3x5 pixel font for quiet subtitle
FONT_3X5: dict[str, list[str]] = {
    "a": [".#.", "#.#", "###", "#.#", "#.#"],
    "b": ["##.", "#.#", "##.", "#.#", "##."],
    "e": ["###", "#..", "##.", "#..", "###"],
    "f": ["###", "#..", "##.", "#..", "#.."],
    "i": ["###", ".#.", ".#.", ".#.", "###"],
    "k": ["#.#", "#.#", "##.", "#.#", "#.#"],
    "m": ["#...#", "##.##", "#.#.#", "#...#", "#...#"],
    "n": ["###", "#.#", "#.#", "#.#", "#.#"],
    "p": ["###", "#.#", "###", "#..", "#.."],
    "r": ["##.", "#.#", "##.", "#.#", "#.#"],
    "s": [".##", "#..", ".#.", "..#", "##."],
    "t": ["###", ".#.", ".#.", ".#.", ".#."],
    "w": ["#...#", "#...#", "#.#.#", "##.##", "#...#"],
    "y": ["#.#", "#.#", ".#.", ".#.", ".#."],
    "&": [".#.", "#.#", ".#.", "#.#", ".##"],
    ",": ["...", "...", "...", ".#.", "#.."],
    "·": ["...", "...", ".#.", "...", "..."],
    " ": ["..", "..", "..", "..", ".."],
}

BAYER_2X2 = (
    (0, 2),
    (3, 1),
)


class PixelCanvas:
    def __init__(self, width: int, height: int, bg: str) -> None:
        self.w = width
        self.h = height
        self.grid: list[list[str]] = [[bg for _ in range(width)] for _ in range(height)]
        # Animated overlays: list of (x, y, w, h, color, css_class)
        self.anim_rects: list[tuple[int, int, int, int, str, str]] = []

    def px(self, x: int, y: int, color: str) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grid[y][x] = color

    def rect(self, x: int, y: int, w: int, h: int, color: str) -> None:
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.px(xx, yy, color)

    def anim(self, x: int, y: int, w: int, h: int, color: str, cls: str) -> None:
        self.anim_rects.append((x, y, w, h, color, cls))

    def draw_text(
        self,
        x: int,
        y: int,
        text: str,
        font: dict[str, list[str]],
        color: str,
        shadow: str | None = None,
        spacing: int = 1,
    ) -> int:
        cx = x
        for ch in text:
            glyph = font[ch]
            gw = len(glyph[0])
            if shadow:
                for gy, row in enumerate(glyph):
                    for gx, bit in enumerate(row):
                        if bit == "#":
                            self.px(cx + gx + 1, y + gy + 1, shadow)
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        self.px(cx + gx, y + gy, color)
            cx += gw + spacing
        return cx

    def to_svg(self, css: str, label: str) -> str:
        """Emit compact, razor-sharp SVG by batching same-color runs into one <path> per color."""
        lines: list[str] = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w * SCALE} {self.h * SCALE}" '
            f'width="100%" shape-rendering="crispEdges" role="img" aria-label="{html.escape(label, quote=True)}">',
            "  <style>",
            css.strip("\n"),
            "  </style>",
        ]
        # Background fill for the most common color? Better: emit one <path> per distinct color
        by_color: dict[str, list[str]] = {}
        for y in range(self.h):
            row = self.grid[y]
            x = 0
            while x < self.w:
                c = row[x]
                x2 = x + 1
                while x2 < self.w and row[x2] == c:
                    x2 += 1
                rw = (x2 - x) * SCALE
                by_color.setdefault(c, []).append(
                    f"M{x * SCALE} {y * SCALE}h{rw}v{SCALE}h-{rw}z"
                )
                x = x2
        for color, cmds in by_color.items():
            lines.append(f'  <path fill="{color}" d="{"".join(cmds)}"/>')
        for ax, ay, aw, ah, color, cls in self.anim_rects:
            lines.append(
                f'  <rect class="{cls}" x="{ax * SCALE}" y="{ay * SCALE}" '
                f'width="{aw * SCALE}" height="{ah * SCALE}" fill="{color}"/>'
            )
        lines.append("</svg>")
        return "\n".join(lines) + "\n"

    def to_png(self, out_path: pathlib.Path) -> None:
        """Write an exact SCALE-upscaled RGB PNG (with static + animated pixels) for visual review."""
        rgb_grid = [[self._hex_to_rgb(c) for c in row] for row in self.grid]
        for ax, ay, aw, ah, color, _ in self.anim_rects:
            rgb = self._hex_to_rgb(color)
            for yy in range(ay, ay + ah):
                for xx in range(ax, ax + aw):
                    if 0 <= xx < self.w and 0 <= yy < self.h:
                        rgb_grid[yy][xx] = rgb

        pw = self.w * SCALE
        ph = self.h * SCALE
        raw = bytearray()
        for y in range(self.h):
            row_bytes = bytearray()
            for x in range(self.w):
                r, g, b = rgb_grid[y][x]
                row_bytes.extend(bytes((r, g, b)) * SCALE)
            for _ in range(SCALE):
                raw.append(0)  # filter type 0
                raw.extend(row_bytes)

        def chunk(tag: bytes, data: bytes) -> bytes:
            return (
                struct.pack("!I", len(data))
                + tag
                + data
                + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)
            )

        ihdr = struct.pack("!IIBBBBB", pw, ph, 8, 2, 0, 0, 0)
        png = (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b"")
        )
        out_path.write_bytes(png)

    @staticmethod
    def _hex_to_rgb(h: str) -> tuple[int, int, int]:
        h = h.lstrip("#")
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def fill_dithered_sky(c: PixelCanvas, bands: list[tuple[int, str]], y_end: int) -> None:
    """Fill sky from y=1..y_end using 2x2 Bayer dithering at band transitions."""
    for y in range(1, y_end):
        # Find active band
        idx = 0
        for i, (by, _) in enumerate(bands):
            if y >= by:
                idx = i
        base_col = bands[idx][1]
        next_col = bands[min(idx + 1, len(bands) - 1)][1]
        next_y = bands[idx + 1][0] if idx + 1 < len(bands) else y_end + 10
        dist = next_y - y
        for x in range(1, W - 1):
            col = base_col
            b = BAYER_2X2[y & 1][x & 1]
            if dist == 1 and b < 3:
                col = next_col
            elif dist == 2 and b < 2:
                col = next_col
            elif dist == 3 and b < 1:
                col = next_col
            c.px(x, y, col)


def draw_scene(mode: str) -> tuple[PixelCanvas, str]:
    if mode == "dark":
        pal = {
            "outer": "#0d1117",
            "border": "#30363d",
            "sky": [
                (1, "#0d1323"),
                (21, "#162138"),
                (28, "#22314d"),
            ],
            "hill_far": "#162033",
            "hill_near": "#101827",
            "tree": "#0c1320",
            "win_light": "#f2cc60",
            "desk_top": "#2b211b",
            "desk_edge": "#3d2f27",
            "desk_body": "#1d1612",
            "desk_grain": "#251c17",
            "desk_glow_a": "#39342d",
            "desk_glow_b": "#4f3e2a",
            "laptop_body": "#30363d",
            "laptop_bezel": "#161b22",
            "screen_bg": "#0d1520",
            "screen_hi": "#58a6ff",
            "screen_ok": "#3fb950",
            "mug_body": "#c9d1d9",
            "mug_shade": "#8b949e",
            "coffee": "#6e472b",
            "steam": "#8b949e",
            "board_case": "#1f2630",
            "board_top": "#2d3642",
            "board_vent": "#0d1117",
            "led_on": "#3fb950",
            "led_dim": "#196c2e",
            "lamp_metal": "#484f58",
            "lamp_shade": "#6e7681",
            "lamp_bulb": "#ffd479",
            "lamp_cone": "#382f22",
            "text_main": "#e6edf3",
            "text_shadow": "#090d18",
            "text_sub": "#8b949e",
            "moon": "#e6edf3",
            "moon_shade": "#b1bac4",
            "star_a": "#e6edf3",
            "star_b": "#79c0ff",
        }
    else:
        pal = {
            "outer": "#ffffff",
            "border": "#d0d7de",
            "sky": [
                (1, "#9cc0e6"),
                (21, "#c7ddf0"),
                (27, "#eed3b8"),
            ],
            "hill_far": "#7d8fa8",
            "hill_near": "#53657d",
            "tree": "#3d4d63",
            "win_light": "#fff2b2",
            "desk_top": "#8c6548",
            "desk_edge": "#a67c5c",
            "desk_body": "#6e4d36",
            "desk_grain": "#7c583f",
            "desk_glow_a": "#9c785c",
            "desk_glow_b": "#b88e66",
            "laptop_body": "#57606a",
            "laptop_bezel": "#24292f",
            "screen_bg": "#1b2636",
            "screen_hi": "#79c0ff",
            "screen_ok": "#3fb950",
            "mug_body": "#f6f8fa",
            "mug_shade": "#c8d1da",
            "coffee": "#5c3a21",
            "steam": "#f6f8fa",
            "board_case": "#424a53",
            "board_top": "#57606a",
            "board_vent": "#24292f",
            "led_on": "#2da44e",
            "led_dim": "#1a7f37",
            "lamp_metal": "#57606a",
            "lamp_shade": "#424a53",
            "lamp_bulb": "#fff0b3",
            "lamp_cone": "#c99f72",
            "text_main": "#1f2328",
            "text_shadow": "#d8e6f5",
            "text_sub": "#3b4754",
            "sun": "#fff3c4",
            "sun_core": "#ffe082",
            "cloud_hi": "#ffffff",
            "cloud_lo": "#dce8f5",
        }

    c = PixelCanvas(W, H, pal["outer"])

    # 1. Dithered sky
    fill_dithered_sky(c, pal["sky"], 34)

    # 2. Celestial body + atmosphere
    if mode == "dark":
        # Crescent moon at (126, 9)
        mx, my = 126, 9
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                d_main = dx * dx + dy * dy
                d_cut = (dx - 2) * (dx - 2) + (dy + 1) * (dy + 1)
                if d_main <= 14 and d_cut > 10:
                    col = pal["moon"] if dx <= 0 else pal["moon_shade"]
                    c.px(mx + dx, my + dy, col)
        # Subtle twinkling stars in open upper-right sky only
        stars = [
            (99, 6, "tw-a", pal["star_a"]),
            (108, 12, "tw-b", pal["star_b"]),
            (116, 5, "tw-c", pal["star_a"]),
            (138, 7, "tw-b", pal["star_a"]),
            (143, 14, "tw-a", pal["star_b"]),
            (94, 10, "tw-c", pal["star_a"]),
            (121, 13, "tw-a", pal["star_b"]),
            (136, 18, "tw-c", pal["star_a"]),
            (90, 4, "tw-b", pal["star_b"]),
        ]
        for sx, sy, cls, col in stars:
            c.anim(sx, sy, 1, 1, col, cls)
    else:
        # Soft morning sun at (127, 10)
        sx, sy = 127, 10
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d = dx * dx + dy * dy
                if d <= 9:
                    c.px(sx + dx, sy + dy, pal["sun_core"] if d <= 4 else pal["sun"])
        # Two gentle pixel clouds (static crisp pixel-art clouds with subtle drift)
        def draw_cloud(cx: int, cy: int, width: int) -> None:
            for dx in range(width):
                c.px(cx + dx, cy, pal["cloud_hi"])
                c.px(cx + dx, cy + 1, pal["cloud_lo"])
            for dx in range(2, width - 2):
                c.px(cx + dx, cy - 1, pal["cloud_hi"])
            for dx in range(4, width - 5):
                c.px(cx + dx, cy - 2, pal["cloud_hi"])

        draw_cloud(94, 8, 16)
        draw_cloud(110, 17, 12)

    # 3. Distant layered hills
    for x in range(1, W - 1):
        h_far = int(28 - 2.6 * math.sin(x * 0.045 + 0.4) - 1.4 * math.sin(x * 0.11))
        for y in range(h_far, 34):
            c.px(x, y, pal["hill_far"])

    for x in range(1, W - 1):
        h_near = int(31 - 1.8 * math.sin(x * 0.065 + 2.1) - 0.9 * math.cos(x * 0.14))
        for y in range(h_near, 34):
            c.px(x, y, pal["hill_near"])

    # Crisp pine tree silhouettes along near ridge
    for tx in (6, 10, 14, 58, 63, 66, 82, 86, 118, 141, 145):
        base_y = 33
        th = 4 + (tx % 3)
        for step in range(th):
            half = step // 2
            y = base_y - th + step
            for dx in range(-half, half + 1):
                c.px(tx + dx, y, pal["tree"])
        c.px(tx, base_y, pal["tree"])

    # Tiny distant hillside house lights in dark mode
    if mode == "dark":
        c.px(73, 31, pal["win_light"])
        c.px(75, 31, pal["win_light"])
        c.px(114, 32, pal["win_light"])

    # 4. Warm wooden desk sill (y = 34..42)
    c.rect(1, 34, W - 2, 1, pal["desk_edge"])
    c.rect(1, 35, W - 2, 3, pal["desk_top"])
    c.rect(1, 38, W - 2, 5, pal["desk_body"])
    # Subtle wood grain streaks
    for gx, gy, gw in [(6, 39, 14), (30, 41, 18), (62, 39, 22), (96, 41, 16), (124, 39, 15)]:
        c.rect(gx, gy, gw, 1, pal["desk_grain"])

    # Warm desk lamp stepped light pool (softly tapered on desk top)
    for x in range(122, 135):
        c.px(x, 34, pal["desk_glow_b"])
        c.px(x, 35, pal["desk_glow_b"])
    for x in range(124, 133):
        c.px(x, 36, pal["desk_glow_b"])
    for x in range(119, 137):
        if x < 122 or x >= 135:
            c.px(x, 34, pal["desk_glow_a"])
            c.px(x, 35, pal["desk_glow_a"])
    for x in range(121, 135):
        if x < 124 or x >= 133:
            c.px(x, 36, pal["desk_glow_a"])

    # Soft screen reflection on desk in front of laptop
    for x in range(16, 38):
        if ((x + 35) & 1) == 0:
            c.px(x, 36, pal["desk_glow_a"])

    # 5. Foreground objects on the desk
    # 5a. Compact laptop / terminal (x=17..36, y=24..35)
    c.rect(18, 24, 18, 10, pal["laptop_body"])
    c.rect(19, 25, 16, 8, pal["laptop_bezel"])
    c.rect(20, 26, 14, 6, pal["screen_bg"])
    # Tiny code/hex lines on screen
    c.rect(21, 27, 5, 1, pal["screen_ok"])
    c.rect(27, 27, 4, 1, pal["screen_hi"])
    c.rect(21, 29, 8, 1, pal["screen_hi"])
    c.rect(21, 31, 3, 1, pal["screen_ok"])
    # Blinking cursor on laptop screen
    c.anim(25, 31, 2, 1, pal["screen_ok"], "cur")
    # Laptop base & lip
    c.rect(16, 34, 22, 2, pal["laptop_body"])
    c.rect(24, 34, 6, 1, pal["laptop_bezel"])

    # 5b. Steaming chai mug (x=42..49, y=30..35)
    c.rect(42, 30, 6, 6, pal["mug_body"])
    c.rect(46, 30, 2, 6, pal["mug_shade"])
    c.rect(43, 30, 4, 1, pal["coffee"])
    # Handle
    c.px(48, 31, pal["mug_shade"])
    c.px(49, 32, pal["mug_shade"])
    c.px(49, 33, pal["mug_shade"])
    c.px(48, 34, pal["mug_shade"])
    # 3-frame gentle rising pixel steam
    c.anim(44, 28, 1, 1, pal["steam"], "st-1")
    c.anim(45, 27, 1, 1, pal["steam"], "st-2")
    c.anim(44, 26, 1, 1, pal["steam"], "st-3")
    c.anim(46, 28, 1, 1, pal["steam"], "st-2")
    c.anim(45, 25, 1, 1, pal["steam"], "st-1")

    # 5c. Miniature hardware dev-board / router (x=94..111, y=31..35)
    c.rect(94, 31, 18, 4, pal["board_case"])
    c.rect(95, 31, 16, 1, pal["board_top"])
    # Cooling vents
    for vx in (96, 98, 100, 102):
        c.px(vx, 33, pal["board_vent"])
    # Tiny stub antenna
    c.rect(96, 27, 1, 4, pal["lamp_metal"])
    # Status LEDs (1 steady dim + 1 calm pulsing emerald)
    c.px(107, 33, pal["led_dim"])
    c.anim(109, 33, 1, 1, pal["led_on"], "led")

    # 5d. Minimalist desk lamp (x=125..137, y=22..35)
    # Base & arm
    c.rect(131, 34, 7, 2, pal["lamp_metal"])
    c.rect(135, 27, 2, 7, pal["lamp_metal"])
    c.rect(133, 25, 3, 2, pal["lamp_metal"])
    c.rect(130, 23, 4, 2, pal["lamp_metal"])
    # Shade + warm bulb
    c.rect(125, 24, 7, 2, pal["lamp_shade"])
    c.rect(124, 26, 9, 1, pal["lamp_shade"])
    c.rect(126, 27, 5, 1, pal["lamp_bulb"])
    # Subtle dithered light beam under lamp
    for ly, lx1, lx2 in [(28, 125, 132), (29, 124, 133), (30, 123, 134), (31, 122, 135)]:
        for lx in range(lx1, lx2):
            if ((lx + ly) & 1) == 0 and c.grid[ly][lx] in (
                pal["sky"][-1][1],
                pal["sky"][-2][1],
                pal["hill_far"],
                pal["hill_near"],
            ):
                c.px(lx, ly, pal["lamp_cone"])

    # 6. Unified Pixel-Bitmap Typography in calm open upper-left sky
    c.draw_text(
        10,
        7,
        "bilal murtaza",
        FONT_5X7,
        color=pal["text_main"],
        shadow=pal["text_shadow"],
        spacing=1,
    )
    c.draw_text(
        10,
        17,
        "pakistan · web, apps & infra",
        FONT_3X5,
        color=pal["text_sub"],
        shadow=None,
        spacing=1,
    )

    # 7. Crisp 1-pixel frame with subtle corner cutouts
    c.rect(0, 0, W, 1, pal["border"])
    c.rect(0, H - 1, W, 1, pal["border"])
    c.rect(0, 0, 1, H, pal["border"])
    c.rect(W - 1, 0, 1, H, pal["border"])
    for cx, cy in ((0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)):
        c.px(cx, cy, pal["outer"])

    css = """
    @keyframes blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
    @keyframes twA { 0%, 100% { opacity: 0.95; } 50% { opacity: 0.2; } }
    @keyframes twB { 0%, 100% { opacity: 0.25; } 55% { opacity: 0.95; } }
    @keyframes twC { 0%, 100% { opacity: 0.85; } 40% { opacity: 0.15; } }
    @keyframes st1 { 0%, 33% { opacity: 0.7; } 34%, 100% { opacity: 0.1; } }
    @keyframes st2 { 0%, 33% { opacity: 0.1; } 34%, 66% { opacity: 0.65; } 67%, 100% { opacity: 0.1; } }
    @keyframes st3 { 0%, 66% { opacity: 0.1; } 67%, 100% { opacity: 0.55; } }
    @keyframes led { 0%, 75% { opacity: 1; } 76%, 100% { opacity: 0.25; } }
    .cur { animation: blink 1.1s steps(1, end) infinite; }
    .tw-a { animation: twA 3.6s ease-in-out infinite; }
    .tw-b { animation: twB 4.8s ease-in-out infinite; }
    .tw-c { animation: twC 5.8s ease-in-out infinite; }
    .st-1 { animation: st1 3.0s steps(1, end) infinite; }
    .st-2 { animation: st2 3.0s steps(1, end) infinite; }
    .st-3 { animation: st3 3.0s steps(1, end) infinite; }
    .led { animation: led 2.8s steps(1, end) infinite; }
    """
    return c, css


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent.parent
    assets = root / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    preview_dir = root.parent

    for mode in ("dark", "light"):
        canvas, css = draw_scene(mode)
        svg = canvas.to_svg(
            css=css,
            label="bilal murtaza — pakistan · web, apps & infra",
        )
        svg_path = assets / f"banner-{mode}.svg"
        svg_path.write_text(svg, encoding="utf-8", newline="\n")
        png_path = preview_dir / f"preview-{mode}.png"
        canvas.to_png(png_path)
        print(f"Wrote {svg_path.name} ({len(svg)} bytes) and {png_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
