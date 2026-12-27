#!/usr/bin/env python3
"""
Builds Harsh Trivedi's GitHub Profile README.md, 21:9 animated 16-bit gaming
sprite hero banner (assets/banner.svg), footer cover (assets/footer-cover.svg),
and custom badge SVGs from:

- https://api.github.com/users/harsh98trivedi
- https://raw.githubusercontent.com/harsh98trivedi/harsh98trivedi.github.io/refs/heads/master/_data/projects.yml
- https://raw.githubusercontent.com/harsh98trivedi/harsh98trivedi.github.io/refs/heads/master/_data/volunteering.yml
- https://raw.githubusercontent.com/harsh98trivedi/harsh98trivedi.github.io/refs/heads/master/_data/owner.yml
- https://harshtrivedi.in/for-agents.md
- https://harshtrivedi.in/llms.txt
- https://harshtrivedi.in/api/portfolio
"""

from __future__ import annotations

import base64
import html
import io
import json
import re
import sys
import textwrap
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
BANNER_PATH = ASSETS_DIR / "banner.svg"
FOOTER_PATH = ASSETS_DIR / "footer-cover.svg"
COVER_SRC = ASSETS_DIR / "cover-figma.png"
SPRITE_64_PATH = ROOT / "scripts" / "sprite-64bit.png"
SPRITE_WAVE_PATH = ROOT / "scripts" / "sprite-wave-64bit.png"
README_PATH = ROOT / "README.md"

THEME = {
    "bg": "#080b12",
    "surface": "#0f1522",
    "surface_hover": "#162036",
    "border": "#1f2a40",
    "ink": "#f4f6fb",
    "muted": "#94a3b8",
    "dark_ink": "#080b12",
    # Signature 5 colors
    "orange": "#f24e1e",
    "coral": "#ff7262",
    "purple": "#a259ff",
    "blue": "#1abcfe",
    "green": "#0acf83",
    # Complementary harmonious tones
    "amber": "#fbbf24",
    "rose": "#f43f5e",
    "pink": "#ec4899",
    "indigo": "#6366f1",
    "teal": "#2dd4bf",
}

SOURCES = {
    "github_api": "https://api.github.com/users/harsh98trivedi",
    "projects_yml": "https://raw.githubusercontent.com/harsh98trivedi/harsh98trivedi.github.io/refs/heads/master/_data/projects.yml",
    "volunteering_yml": "https://raw.githubusercontent.com/harsh98trivedi/harsh98trivedi.github.io/refs/heads/master/_data/volunteering.yml",
    "owner_yml": "https://raw.githubusercontent.com/harsh98trivedi/harsh98trivedi.github.io/refs/heads/master/_data/owner.yml",
    "for_agents_md": "https://harshtrivedi.in/for-agents.md",
    "llms_txt": "https://harshtrivedi.in/llms.txt",
    "portfolio_json": "https://harshtrivedi.in/api/portfolio",
}

ICON_PATHS = {
    "linkedin": '<path d="M19 3a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h14m-.5 15.5v-5.3a3.26 3.26 0 0 0-3.26-3.26c-.85 0-1.84.52-2.28 1.3v-1.11h-2.79v8.37h2.79v-4.93c0-.77.62-1.4 1.39-1.4a1.4 1.4 0 0 1 1.4 1.4v4.93h2.75M6.88 8.56a1.68 1.68 0 0 0 1.68-1.68c0-.93-.75-1.69-1.68-1.69a1.69 1.69 0 0 0-1.69 1.69c0 .93.76 1.68 1.69 1.68m1.39 9.94v-8.37H5.5v8.37h2.77z"/>',
    "x": '<path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/>',
    "instagram": '<path d="M7.8 2h8.4C19.4 2 22 4.6 22 7.8v8.4a5.8 5.8 0 0 1-5.8 5.8H7.8C4.6 22 2 19.4 2 16.2V7.8A5.8 5.8 0 0 1 7.8 2m-.2 2A3.6 3.6 0 0 0 4 7.6v8.8C4 18.39 5.61 20 7.6 20h8.8a3.6 3.6 0 0 0 3.6-3.6V7.6C20 5.61 18.39 4 16.4 4H7.6m9.65 1.5a1.25 1.25 0 0 1 1.25 1.25A1.25 1.25 0 0 1 17.25 8 1.25 1.25 0 0 1 16 6.75a1.25 1.25 0 0 1 1.25-1.25M12 7a5 5 0 0 1 5 5 5 5 0 0 1-5 5 5 5 0 0 1-5-5 5 5 0 0 1 5-5m0 2a3 3 0 0 0-3 3 3 3 0 0 0 3 3 3 3 0 0 0 3-3 3 3 0 0 0-3-3z"/>',
    "behance": '<path fill-rule="evenodd" clip-rule="evenodd" d="M1 5.5h5.6c2.6 0 4.3 1.15 4.3 3.45 0 1.4-.7 2.45-1.95 2.9 1.6.4 2.45 1.6 2.45 3.3 0 2.65-2 4.1-4.85 4.1H1V5.5zm3.15 5.45h2.1c1 0 1.6-.45 1.6-1.35 0-.9-.55-1.35-1.6-1.35h-2.1v2.7zm0 5.55h2.3c1.15 0 1.75-.5 1.75-1.5 0-1.05-.6-1.55-1.8-1.55h-2.25v3.05zM15.1 6.75h5.8v1.7h-5.8v-1.7zm3.1 2.75c3.25 0 4.9 2.3 4.9 5.55h-7.15c.1 1.45 1.05 2.25 2.4 2.25 1 0 1.7-.4 2.1-1.15h2.55c-.65 2.05-2.3 3.35-4.7 3.35-3.2 0-5.2-2.1-5.2-5.1 0-2.9 2.05-4.9 5.1-4.9zm-2.2 3.85h4.2c-.15-1.2-.9-1.9-2.05-1.9-1.2 0-2 .7-2.15 1.9z"/>',
    "youtube": '<path d="M10 15l5.19-3L10 9v6m11.56-7.83c.13.47.22 1.1.28 1.9.07.8.1 1.49.1 2.09L22 12c0 2.19-.16 3.8-.44 4.83-.25.9-.83 1.48-1.73 1.73-.47.13-1.33.22-2.65.28-1.3.07-2.49.1-3.59.1L12 19c-4.19 0-6.8-.16-7.83-.44-.9-.25-1.48-.83-1.73-1.73-.13-.47-.22-1.1-.28-1.9-.07-.8-.1-1.49-.1-2.09L2 12c0-2.19.16-3.8.44-4.83.25-.9.83-1.48 1.73-1.73.47-.13 1.33-.22 2.65-.28 1.3-.07 2.49-.1 3.59-.1L12 5c4.19 0 6.8.16 7.83.44.9.25 1.48.83 1.73 1.73z"/>',
    "github": '<path d="M12 2A10 10 0 0 0 2 12c0 4.42 2.87 8.17 6.84 9.5.5.08.66-.23.66-.5v-1.69c-2.77.6-3.36-1.34-3.36-1.34-.46-1.16-1.11-1.47-1.11-1.47-.91-.62.07-.6.07-.6 1 .07 1.53 1.03 1.53 1.03.87 1.52 2.34 1.07 2.91.83.09-.65.35-1.09.63-1.34-2.22-.25-4.55-1.11-4.55-4.92 0-1.11.38-2 1.03-2.71-.1-.25-.45-1.29.1-2.64 0 0 .84-.27 2.75 1.02.79-.22 1.65-.33 2.5-.33.85 0 1.71.11 2.5.33 1.91-1.29 2.75-1.02 2.75-1.02.55 1.35.2 2.39.1 2.64.65.71 1.03 1.6 1.03 2.71 0 3.82-2.34 4.66-4.57 4.91.36.31.69.92.69 1.85V21c0 .27.16.59.67.5C19.14 20.16 22 16.42 22 12A10 10 0 0 0 12 2z"/>',
    "mail": '<path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2m0 4-8 5-8-5V6l8 5 8-5v2z"/>',
    "globe": '<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20m6.93 6h-3.17a15.3 15.3 0 0 0-1.45-3.68A8.03 8.03 0 0 1 18.93 8M12 4.04c.83 1.2 1.48 2.53 1.91 3.96h-3.82c.43-1.43 1.08-2.76 1.91-3.96M4.26 14a7.8 7.8 0 0 1 0-4h3.38c-.1.66-.14 1.32-.14 2 0 .68.06 1.34.14 2H4.26m.81 2h3.17c.33 1.31.82 2.55 1.45 3.68A8.03 8.03 0 0 1 5.07 16m3.17-8H5.07a8.03 8.03 0 0 1 4.62-3.68C9.06 5.45 8.57 6.69 8.24 8M12 19.96c-.83-1.2-1.48-2.53-1.91-3.96h3.82c-.43 1.43-1.08 2.76-1.91 3.96M14.34 14H9.66c-.1-.66-.16-1.32-.16-2 0-.68.06-1.35.16-2h4.68c.09.65.16 1.32.16 2 0 .68-.07 1.34-.16 2m.25 5.68c.63-1.13 1.12-2.37 1.45-3.68h3.17a8.03 8.03 0 0 1-4.62 3.68M16.36 14c.08-.66.14-1.32.14-2 0-.68-.06-1.34-.14-2h3.38a7.8 7.8 0 0 1 0 4h-3.38z"/>',
}

# Handcrafted 26x30 16-bit RPG/platformer character sprite modeled after Harsh's photo
SPRITE_PALETTE = {
    ".": None,
    "o": "#0e0c10",
    "h": "#1c171a",
    "H": "#2f262a",
    "r": "#4a3d42",
    "s": "#ebb98f",
    "S": "#f6cfa9",
    "d": "#cf956c",
    "c": "#e98f82",
    "e": "#211614",
    "w": "#ffffff",
    "m": "#c86d67",
    "M": "#e6908a",
    "k": "#1f222a",
    "K": "#2e323e",
    "q": "#14161b",
    "z": "#697082",
    "Z": "#9aa3b5",
}

SPRITE_ROWS = [
    ".........oohhhho..........",
    ".......ohHHhHHhhho........",
    "......ohHrrHHHhHHho.......",
    ".....ohHHhHHhhHHhHho......",
    ".....ohhhhHHhHhhHHho......",
    "....ohHHhHhhhhhhHHho......",
    "....ohHhhhsssssshhho......",
    "....ohhhssSSSSSSssho......",
    ".....osSSSSSSSSSSSso......",
    ".....osSeeeSSSeeeSdo......",
    ".....osSSSSSSSSSSSdo......",
    "....odsSSeweSSewesSdo.....",
    "....odsSSeeeSSeeesSdo.....",
    ".....osSSssssSssSSdo......",
    ".....osScSSssdssScdo......",
    ".....oeeSSSSSSSSSeeo......",
    ".....oeessemMMmeseeo......",
    "......oeeeessssseeeo......",
    "......oeeeeeeeeeeeeo......",
    ".......oeeeeeeeeeeo.......",
    "........osdddddso.........",
    "......ookkdsdsdkkoo.......",
    "....ookKkkkqsqkkkKkoo.....",
    "...okKkkKkkqZqkkkKkkko....",
    "...okKkkKkzkkkzkkKkkko....",
    "..okKkkkkkzkzzkkkKkkkko...",
    "..okKkkkkkqkzzkqkKkkkko...",
    "..oqkqkKkkqkzZkqkKkqkqo...",
    "..oqqqqKkkqkzZkqkKkqqqo...",
    "..oqqqqKkkqkzZkqkKkqqqo...",
]

WAVE_ARM_ROWS = [
    ".o.o.o..",
    "oSoSoSo.",
    "oSSSSSo.",
    ".oSSSoo.",
    "..oSSSo.",
    "..oSSo..",
    ".okKko..",
    ".okKko..",
    ".okKko..",
    "okKKo...",
    "oKKo....",
    ".oo.....",
]


def fetch_image_data_uri(url: str, size: tuple[int, int] = (220, 110), quality: int = 82) -> str:
    """Download a project meta image and embed as a compact JPEG data URI."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read()
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        # Center-crop to 2:1 aspect before resizing
        w, h = im.size
        target_ratio = size[0] / size[1]
        if w / h > target_ratio:
            nw = int(h * target_ratio)
            left = (w - nw) // 2
            im = im.crop((left, 0, left + nw, h))
        else:
            nh = int(w / target_ratio)
            top = (h - nh) // 2
            im = im.crop((0, top, w, top + nh))
        im = im.resize(size, Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=quality, optimize=True)
        return f"data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode('ascii')}"
    except Exception as exc:
        print(f"  [WARN] Could not embed project image {url}: {exc}", file=sys.stderr)
        return ""


def render_ht_logo_svg(size: int = 44) -> str:
    """Pure SVG recreation of Harsh's HT smiling monogram logo (zero PNG!)."""
    return f'''<g>
      <circle cx="22" cy="22" r="20.5" fill="#ffffff" stroke="#3b1d5a" stroke-width="2.6"/>
      <g fill="#12091c">
        <rect x="11" y="10" width="3.6" height="14" rx="0.6"/>
        <rect x="18.2" y="10" width="3.6" height="14" rx="0.6"/>
        <rect x="11" y="15.3" width="10.8" height="3.2"/>
        <rect x="23.5" y="10" width="10" height="3.4" rx="0.6"/>
        <rect x="26.7" y="10" width="3.6" height="14" rx="0.6"/>
      </g>
      <path d="M15.2,26.2 C15.2,32.6 28.8,32.6 28.8,26.2" fill="none" stroke="#4f2269" stroke-width="3.6" stroke-linecap="round"/>
    </g>'''


def sprite_namaste_to_svg(path: Path, origin_x: float, origin_y: float, pixel_size: float) -> str:
    """
    Convert the 64-bit sprite PNG (112x120) directly into crisp RLE SVG <rect> elements.
    Because the sprite already has a pure flat #0d1424 background, rendering it straight
    without flood-fill preserves 100% razor-sharp edges with zero freckles or collar chops.
    """
    im = Image.open(path).convert("RGB")
    w, h = im.size
    pixels = im.load()

    rects: list[str] = []
    for y in range(h):
        x = 0
        while x < w:
            r, g, b = pixels[x, y]
            col = f"#{r:02x}{g:02x}{b:02x}"
            start = x
            while x + 1 < w:
                nr, ng, nb = pixels[x + 1, y]
                if f"#{nr:02x}{ng:02x}{nb:02x}" != col:
                    break
                x += 1
            rw = (x - start + 1) * pixel_size + 0.35
            rx = origin_x + start * pixel_size
            ry = origin_y + y * pixel_size
            rects.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{pixel_size + 0.35:.1f}" fill="{col}"/>')
            x += 1
    return "\n          ".join(rects)


def fetch_text(url: str, timeout: int = 25) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "harsh98trivedi-profile-builder/1.0",
            "Accept": "application/vnd.github+json, text/plain, */*",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def esc(value: Any) -> str:
    return html.escape(str(value or ""), quote=True)


def md_esc(value: Any) -> str:
    s = str(value or "").replace("\r", " ").replace("\n", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s.replace("|", "\\|")


def clean_dashes(text: str) -> str:
    s = str(text or "")
    s = s.replace(" — ", ", ").replace("—", ", ")
    s = s.replace(" – ", " to ").replace("–", " to ")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2018", "'").replace("\u2019", "'")
    return s


def first_sentence(text: str, max_len: int = 160) -> str:
    text = clean_dashes(re.sub(r"\s+", " ", (text or "").strip()))
    if not text:
        return ""
    if len(text) <= max_len:
        return text
    parts = re.split(r"(?<=[.!?])\s+", text)
    out = parts[0]
    if len(out) <= max_len:
        if len(parts) > 1 and len(out) + 1 + len(parts[1]) <= max_len:
            return f"{out} {parts[1]}"
        return out
    return out[: max_len - 1].rstrip() + "..."


def image_to_data_uri(path: Path, size: tuple[int, int] | None = None, fmt: str = "PNG", quality: int = 86) -> str:
    im = Image.open(path)
    im = im.convert("RGB") if fmt.upper() == "JPEG" else im.convert("RGBA")
    if size:
        im = im.resize(size, Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    if fmt.upper() == "JPEG":
        im.save(buf, "JPEG", quality=quality, optimize=True)
        mime = "image/jpeg"
    else:
        im.save(buf, "PNG", optimize=True)
        mime = "image/png"
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build_matrix_rain(width: int, height: int, columns: int = 24, seed_offset: int = 0) -> str:
    """Generate subtle vertical Matrix falling code columns using ONLY Harsh's personal words/numbers."""
    words = [
        "TECHETARIAN",
        "HARSHTRIVEDI",
        "BRUTUS",
        "MEGALEOLIVE",
        "SKYSCRAPERS",
        "1998",
        "2208",
        "2836",
        "KANPUR",
    ]
    rain_colors = [THEME["green"], THEME["teal"], THEME["blue"], THEME["indigo"], THEME["purple"], THEME["pink"]]
    out: list[str] = []
    step = max(38, width // columns)
    rows_needed = max(10, height // 24)
    for i in range(columns):
        idx = i + seed_offset
        x = 18 + i * step + (idx % 3) * 7
        if x > width - 14:
            continue
        dur = 9 + (idx * 7) % 11
        delay = -((idx * 3.1) % dur)
        color = rain_colors[idx % len(rain_colors)]
        opacity = 0.16 if idx % 2 == 0 else 0.09
        word = words[idx % len(words)]
        # Build vertical stream spelling out the exact personal word/number
        col_chars = "".join(
            f'<tspan x="{x}" dy="16">{esc(word[r % len(word)])}</tspan>'
            for r in range(rows_needed)
        )
        out.append(
            f'<text class="mono matrix-col" x="{x}" y="0" font-size="11.5" fill="{color}" '
            f'fill-opacity="{opacity}" style="animation-duration:{dur}s;animation-delay:{delay:.1f}s;">'
            f"{col_chars}</text>"
        )
    return "\n      ".join(out)
def sprite_wave_split_svg(path: Path, origin_x: float, origin_y: float, pixel_size: float) -> tuple[str, str, float, float]:
    """
    Split the 64-bit waving sprite (solid flat #0e1526 background!) into:
    1) base body (with hand area replaced by exact solid bg color -> ZERO gaps/freckles!)
    2) isolated waving hand layer pivoted cleanly at the wrist.
    """
    im = Image.open(path).convert("RGB")
    w, h = im.size
    pixels = im.load()
    br, bg_g, bb = pixels[4, 4]
    bg_hex = f"#{br:02x}{bg_g:02x}{bb:02x}"

    hx0, hx1, hy0, hy1 = 83, 112, 46, 89
    is_hand = [[False] * w for _ in range(h)]
    for y in range(hy0, min(hy1, h)):
        for x in range(hx0, min(hx1, w)):
            r, g, b = pixels[x, y]
            if r > 140 and r > g + 12 and g > b + 8:
                is_hand[y][x] = True

    # Tight 1px outline mask for the moving hand layer
    hand_mask = [row[:] for row in is_hand]
    for y in range(hy0, min(hy1, h)):
        for x in range(hx0, min(hx1, w)):
            if not is_hand[y][x]:
                r, g, b = pixels[x, y]
                if r + g + b < 130:
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = y + dy, x + dx
                            if 0 <= ny < h and 0 <= nx < w and is_hand[ny][nx]:
                                hand_mask[y][x] = True

    # Wider 3px erase mask for the base layer so ZERO anti-aliased fringe/outline stays behind!
    base_erase = [row[:] for row in hand_mask]
    for y in range(max(0, hy0 - 3), min(hy1 + 3, h)):
        for x in range(max(0, hx0 - 3), min(hx1 + 3, w)):
            if not hand_mask[y][x]:
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < h and 0 <= nx < w and hand_mask[ny][nx]:
                            r, g, b = pixels[x, y]
                            # Erase any residual dark/warm halo pixel around fingers/thumb (protect dark navy sleeve below y=85)
                            if y < 85 and (r + g + b < 240 or (r > g + 8)):
                                base_erase[y][x] = True

    wrist_gx, wrist_gy = 98, 88
    wrist_x = origin_x + wrist_gx * pixel_size
    wrist_y = origin_y + wrist_gy * pixel_size

    base_rects: list[str] = []
    for y in range(h):
        x = 0
        while x < w:
            col = bg_hex if base_erase[y][x] else f"#{pixels[x, y][0]:02x}{pixels[x, y][1]:02x}{pixels[x, y][2]:02x}"
            start = x
            while x + 1 < w:
                ncol = bg_hex if base_erase[y][x + 1] else f"#{pixels[x + 1, y][0]:02x}{pixels[x + 1, y][1]:02x}{pixels[x + 1, y][2]:02x}"
                if ncol != col:
                    break
                x += 1
            base_rects.append(
                f'<rect x="{origin_x + start * pixel_size:.1f}" y="{origin_y + y * pixel_size:.1f}" '
                f'width="{(x - start + 1) * pixel_size + 0.35:.1f}" height="{pixel_size + 0.35:.1f}" fill="{col}"/>'
            )
            x += 1

    hand_rects: list[str] = []
    for y in range(hy0, min(hy1, h)):
        x = hx0
        while x < min(hx1, w):
            if not hand_mask[y][x]:
                x += 1
                continue
            r, g, b = pixels[x, y]
            col = f"#{r:02x}{g:02x}{b:02x}"
            start = x
            while x + 1 < min(hx1, w) and hand_mask[y][x + 1]:
                nr, ng, nb = pixels[x + 1, y]
                if f"#{nr:02x}{ng:02x}{nb:02x}" != col:
                    break
                x += 1
            hand_rects.append(
                f'<rect x="{(start - wrist_gx) * pixel_size:.1f}" y="{(y - wrist_gy) * pixel_size:.1f}" '
                f'width="{(x - start + 1) * pixel_size + 0.35:.1f}" height="{pixel_size + 0.35:.1f}" fill="{col}"/>'
            )
            x += 1

    return "\n          ".join(base_rects), "\n              ".join(hand_rects), wrist_x, wrist_y


def render_social_icon_btn(x: int, y: int, url: str, icon_key: str, label: str, hover_color: str, size: int = 36) -> str:
    """Position on OUTER <g transform>, hover animation on INNER <g class='social-btn'> (prevents jump!)."""
    icon_svg = ICON_PATHS[icon_key]
    pad = (size - 18) / 2
    return f'''<a href="{esc(url)}" target="_blank" aria-label="{esc(label)}">
          <g transform="translate({x}, {y})">
            <g class="social-btn">
              <rect class="s-bg" width="{size}" height="{size}" rx="10" fill="{THEME['surface']}" stroke="{THEME['border']}" stroke-width="1.2"/>
              <g transform="translate({pad:.1f}, {pad:.1f}) scale(0.75)" fill="{THEME['ink']}">{icon_svg}</g>
              <rect class="s-ring" width="{size}" height="{size}" rx="10" fill="none" stroke="{hover_color}" stroke-width="1.8" opacity="0"/>
            </g>
          </g>
        </a>'''


def parse_article_date(date_str: str) -> datetime:
    for fmt in ("%b %d, %Y", "%B %d, %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(date_str.strip(), fmt)
        except Exception:
            continue
    return datetime.max


def get_sorted_articles(portfolio: dict[str, Any], llms_text: str) -> list[dict[str, str]]:
    """Return articles sorted oldest to newest with published dates."""
    raw_articles = portfolio.get("articles") or []
    result: list[dict[str, str]] = []
    for a in raw_articles:
        if not isinstance(a, dict) or not a.get("title"):
            continue
        url = str(a.get("canonical_url") or a.get("url") or "").strip()
        date_str = str(a.get("date") or "").strip()
        if url:
            result.append(
                {
                    "title": clean_dashes(str(a["title"]).strip()),
                    "url": url,
                    "date": date_str,
                    "read_time": str(a.get("read_time") or "").strip(),
                }
            )
    if not result and llms_text:
        match = re.search(r"##\s+Articles\s*(.*?)(?=\n##\s+|\Z)", llms_text, flags=re.S)
        if match:
            for line in match.group(1).splitlines():
                m = re.match(r"^\s*-\s*\[([^\]]+)\]\((https?://[^)]+)\)", line)
                if m:
                    result.append({"title": clean_dashes(m.group(1).strip()), "url": m.group(2).strip(), "date": "", "read_time": ""})

    # Sort oldest to newest
    result.sort(key=lambda item: parse_article_date(item["date"]))
    return result


def parse_for_agents_summary(md_text: str) -> str:
    m = re.search(r"##\s+Summary\s*(.*?)(?=\n##\s+|\Z)", md_text, flags=re.S)
    if not m:
        return ""
    return clean_dashes(re.sub(r"\s+", " ", m.group(1).strip()))


def load_all_sources() -> dict[str, Any]:
    print("Fetching profile sources...")
    raw: dict[str, str] = {}
    for key, url in SOURCES.items():
        try:
            raw[key] = fetch_text(url)
            print(f"  [OK] {key} ({len(raw[key]):,} chars)")
        except Exception as exc:
            print(f"  [WARN] Failed to fetch {key}: {exc}", file=sys.stderr)
            raw[key] = ""

    return {
        "github": json.loads(raw["github_api"]) if raw["github_api"] else {},
        "projects_yml": yaml.safe_load(raw["projects_yml"]) if raw["projects_yml"] else [],
        "volunteering_yml": yaml.safe_load(raw["volunteering_yml"]) if raw["volunteering_yml"] else [],
        "owner": yaml.safe_load(raw["owner_yml"]) if raw["owner_yml"] else {},
        "portfolio": json.loads(raw["portfolio_json"]) if raw["portfolio_json"] else {},
        "for_agents_md": raw["for_agents_md"],
        "llms_txt": raw["llms_txt"],
    }


def merge_projects(projects_yml: list[dict], portfolio_projects: list[dict]) -> list[dict]:
    desc_by_link: dict[str, str] = {}
    desc_by_name: dict[str, str] = {}
    for p in portfolio_projects or []:
        if isinstance(p, dict):
            link = str(p.get("link") or p.get("url") or "").rstrip("/").lower()
            name = str(p.get("name") or p.get("title") or "").strip().lower()
            desc = clean_dashes(str(p.get("description") or "").strip())
            if link and desc:
                desc_by_link[link] = desc
            if name and desc:
                desc_by_name[name] = desc

    merged: list[dict] = []
    for p in projects_yml or []:
        if not isinstance(p, dict) or not p.get("name"):
            continue
        link = str(p.get("link") or "").strip()
        name = clean_dashes(str(p.get("name") or "").strip())
        desc = clean_dashes(str(p.get("description") or "").strip())
        if not desc:
            desc = desc_by_link.get(link.rstrip("/").lower()) or desc_by_name.get(name.lower()) or ""
        merged.append(
            {
                "name": name,
                "link": link,
                "image": str(p.get("image") or "").strip(),
                "description": desc,
            }
        )
    return merged


def write_badge_svg(filename: str, label: str, value: str, accent: str, dark_value_text: bool = False) -> None:
    lw = max(76, int(len(label) * 7.6 + 26))
    vw = max(64, int(len(value) * 7.8 + 26))
    tw = lw + vw
    h = 32
    val_text_color = THEME["dark_ink"] if dark_value_text else "#ffffff"

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{tw}" height="{h}" viewBox="0 0 {tw} {h}" role="img" aria-label="{esc(label)}: {esc(value)}">
  <title>{esc(label)}: {esc(value)}</title>
  <defs>
    <clipPath id="bclip"><rect width="{tw}" height="{h}" rx="8"/></clipPath>
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;700&amp;display=swap');
      .t {{ font-family: 'Poppins', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; font-size: 11px; font-weight: 700; letter-spacing: 0.35px; }}
      .badge {{ transition: opacity 0.2s ease; }}
      .badge:hover {{ opacity: 0.86; }}
    </style>
  </defs>
  <g class="badge" clip-path="url(#bclip)">
    <rect x="0" y="0" width="{lw}" height="{h}" fill="{THEME['surface']}"/>
    <rect x="{lw}" y="0" width="{vw}" height="{h}" fill="{accent}"/>
    <text x="{lw / 2:.1f}" y="20" text-anchor="middle" class="t" fill="{THEME['ink']}">{esc(label.upper())}</text>
    <text x="{lw + vw / 2:.1f}" y="20" text-anchor="middle" class="t" fill="{val_text_color}">{esc(value)}</text>
    <rect x="0.75" y="0.75" width="{tw - 1.5}" height="{h - 1.5}" rx="7.5" fill="none" stroke="{THEME['border']}" stroke-width="1.2"/>
  </g>
</svg>
'''
    (ASSETS_DIR / filename).write_text(svg, encoding="utf-8")


def generate_banner_svg(
    data: dict[str, Any],
    projects: list[dict],
    volunteering: list[dict],
    articles: list[dict],
    logo_data_uri: str,
) -> str:
    gh = data["github"]
    owner = data["owner"]
    portfolio = data["portfolio"]
    profile = portfolio.get("profile", {})
    socials = owner.get("socials", {}) or {}

    name = clean_dashes(str(gh.get("name") or profile.get("name") or owner.get("name") or "Harsh Trivedi"))
    login = str(gh.get("login") or profile.get("handle") or "harsh98trivedi")
    company = str(gh.get("company") or "@Techetarian").strip()
    location = str(gh.get("location") or profile.get("location") or owner.get("location") or "India")
    website_url = str(gh.get("blog") or profile.get("website") or "https://harshtrivedi.in").strip()
    if website_url and not website_url.startswith("http"):
        website_url = "https://" + website_url
    website_label = website_url.replace("https://", "").replace("http://", "").rstrip("/")
    blog_url = str(profile.get("blog") or "https://www.techetarian.com")
    blog_label = blog_url.replace("https://", "").replace("www.", "").rstrip("/")
    email = str(profile.get("email") or owner.get("email") or "hi@harshtrivedi.in")
    tagline = clean_dashes(str(owner.get("tagline") or "Inspired by Imagination"))

    linkedin_url = str(socials.get("linkedin") or "https://linkedin.com/in/harsh98trivedi")
    x_url = str(socials.get("twitter") or "https://x.com/harsh98trivedi")
    ig_url = str(socials.get("instagram") or "https://instagram.com/harsh98trivedi")
    be_url = str(socials.get("behance") or "https://behance.net/harsh98trivedi")
    yt_url = str(socials.get("youtube") or "https://youtube.com/@harsh98trivedi")

    public_repos = int(gh.get("public_repos") or profile.get("github_stats", {}).get("public_repos") or len(projects))
    followers = int(gh.get("followers") or profile.get("github_stats", {}).get("followers") or 0)
    following = int(gh.get("following") or profile.get("github_stats", {}).get("following") or 0)
    joined_year = str(gh.get("created_at") or "2017-08-14")[:4]

    raw_bio = clean_dashes(re.sub(r"\s+", " ", str(gh.get("bio") or "").replace("\r", " ").replace("\n", " ")).strip())
    if not raw_bio:
        raw_bio = "Technical Support Engineer and open source contributor. Builds web apps, WordPress plugins, and browser extensions."
    bio_lines = textwrap.wrap(raw_bio, width=62)
    bio_l1 = bio_lines[0] if bio_lines else ""
    bio_l2 = " ".join(bio_lines[1:]) if len(bio_lines) > 1 else ""

    # Pure SVG 64-bit Namaste + Waving transition sprites (112x120 px * 3.5 = exact 392x420 for 16:9!)
    px = 3.5
    ox, oy = 46, 100
    sprite_namaste_rects = sprite_namaste_to_svg(SPRITE_64_PATH, origin_x=ox, origin_y=oy, pixel_size=px)
    if SPRITE_WAVE_PATH.exists():
        sprite_wave_body, sprite_wave_hand, wrist_x, wrist_y = sprite_wave_split_svg(SPRITE_WAVE_PATH, origin_x=ox, origin_y=oy, pixel_size=px)
    else:
        sprite_wave_body, sprite_wave_hand, wrist_x, wrist_y = "", "", ox, oy

    # Pixel-exact natural both-eyes blink coords (aligned to 112x120 grid at px=3.5)
    lx, ly, eye_w, eye_h = ox + 45 * px, oy + 37 * px, 8 * px, 11
    rx = ox + 60 * px

    # Realistic monospace typewriter lines (exact char_w = 10.22px at font-size 17px)
    tw_lines = [
        ("building web apps & WordPress plugins", THEME["green"]),
        ("tinkering with ESP32 & Raspberry Pi", THEME["blue"]),
        ("designing in Figma, Ps & Illustrator", THEME["coral"]),
        ("writing guides on techetarian.com", THEME["purple"]),
    ]
    tw_char_w = 10.22
    tw_x0 = 516.0
    tw_widths = [round(len(t) * tw_char_w + 3, 1) for t, _ in tw_lines]
    tw_clips_svg = (
        f'<clipPath id="typeClip1"><rect x="{tw_x0:.0f}" y="410" width="0" height="34">'
        f'<animate attributeName="width" values="0;{tw_widths[0]};{tw_widths[0]};0;0" keyTimes="0;0.13;0.21;0.25;1" dur="16s" repeatCount="indefinite"/></rect></clipPath>\n    '
        f'<clipPath id="typeClip2"><rect x="{tw_x0:.0f}" y="410" width="0" height="34">'
        f'<animate attributeName="width" values="0;0;{tw_widths[1]};{tw_widths[1]};0;0" keyTimes="0;0.25;0.38;0.46;0.50;1" dur="16s" repeatCount="indefinite"/></rect></clipPath>\n    '
        f'<clipPath id="typeClip3"><rect x="{tw_x0:.0f}" y="410" width="0" height="34">'
        f'<animate attributeName="width" values="0;0;{tw_widths[2]};{tw_widths[2]};0;0" keyTimes="0;0.50;0.63;0.71;0.75;1" dur="16s" repeatCount="indefinite"/></rect></clipPath>\n    '
        f'<clipPath id="typeClip4"><rect x="{tw_x0:.0f}" y="410" width="0" height="34">'
        f'<animate attributeName="width" values="0;0;{tw_widths[3]};{tw_widths[3]};0" keyTimes="0;0.75;0.88;0.96;1" dur="16s" repeatCount="indefinite"/></rect></clipPath>'
    )
    tw_cursor_values = (
        f"{tw_x0:.0f};{tw_x0 + tw_widths[0]:.1f};{tw_x0 + tw_widths[0]:.1f};{tw_x0:.0f};"
        f"{tw_x0:.0f};{tw_x0 + tw_widths[1]:.1f};{tw_x0 + tw_widths[1]:.1f};{tw_x0:.0f};"
        f"{tw_x0:.0f};{tw_x0 + tw_widths[2]:.1f};{tw_x0 + tw_widths[2]:.1f};{tw_x0:.0f};"
        f"{tw_x0:.0f};{tw_x0 + tw_widths[3]:.1f};{tw_x0 + tw_widths[3]:.1f};{tw_x0:.0f}"
    )
    tw_cursor_keys = "0;0.13;0.21;0.25;0.25;0.38;0.46;0.50;0.50;0.63;0.71;0.75;0.75;0.88;0.96;1"

    # Build dynamic Project Gallery Slides (Slide 2: projects 1-4, Slide 3: projects 5-8)
    def tidy_clip(text: str, width: int, max_lines: int) -> list[str]:
        raw = clean_dashes(re.sub(r"\s+", " ", (text or "").strip()))
        if not raw:
            return []
        wrapped = textwrap.wrap(raw, width=width, break_long_words=True, break_on_hyphens=False)
        if len(wrapped) <= max_lines:
            lines = wrapped
            if lines and lines[-1].endswith((",", ";", ":")):
                lines[-1] = lines[-1].rstrip(",;: ") + "..."
            return lines
        lines = wrapped[:max_lines]
        last = lines[-1].rstrip(".,;: ")
        dangling = {"a", "an", "the", "and", "or", "but", "for", "of", "to", "in", "on", "at", "by", "with", "that", "which", "is", "are", "as", "from", "its"}
        words = last.split()
        while len(words) > 1 and words[-1].lower().strip(".,;:") in dangling:
            words.pop()
        lines[-1] = " ".join(words).rstrip(".,;: ") + "..."
        return lines

    def build_project_slide_cards(proj_slice: list[dict], slide_offset: int) -> tuple[list[str], str]:
        accents = [
            THEME["orange"], THEME["teal"], THEME["pink"], THEME["indigo"],
            THEME["amber"], THEME["blue"], THEME["purple"], THEME["green"],
        ]
        clips: list[str] = []
        cards: list[str] = []
        for i, p in enumerate(proj_slice):
            g_idx = slide_offset + i
            col_i = i % 2
            row_i = i // 2
            cx = 472 + col_i * 388
            cy = 200 + row_i * 170
            accent = accents[g_idx % len(accents)]
            p_link = p["link"] or website_url

            title_lines = textwrap.wrap(clean_dashes(p["name"]).strip(), width=21, break_long_words=False)[:2]
            if len(title_lines) == 2 and len(" ".join(title_lines)) < len(clean_dashes(p["name"]).strip()):
                title_lines[1] = title_lines[1].rstrip(".,;: ") + "..."

            p_desc = first_sentence(p["description"] or "", 110)
            max_desc_lines = 3 if len(title_lines) == 1 else 2
            desc_lines = tidy_clip(p_desc, width=27, max_lines=max_desc_lines)

            if len(title_lines) == 1:
                title_svg = f'<text x="156" y="54" class="sans" font-size="14.5" font-weight="700" fill="{THEME["ink"]}">{esc(title_lines[0])}</text>'
                desc_y0 = 80
            else:
                title_svg = (
                    f'<text x="156" y="50" class="sans" font-size="14.5" font-weight="700" fill="{THEME["ink"]}">{esc(title_lines[0])}</text>'
                    f'<text x="156" y="69" class="sans" font-size="14.5" font-weight="700" fill="{THEME["ink"]}">{esc(title_lines[1])}</text>'
                )
                desc_y0 = 96

            desc_svg = "".join(
                f'<text x="156" y="{desc_y0 + li * 19}" class="sans" font-size="12.5" fill="{THEME["muted"]}">{esc(dl)}</text>'
                for li, dl in enumerate(desc_lines)
            )

            thumb_uri = fetch_image_data_uri(p["image"], size=(264, 200), quality=82) if p.get("image") else ""
            clip_id = f"pthumb{g_idx}"
            card_clip_id = f"pcard{g_idx}"
            clips.append(f'<clipPath id="{card_clip_id}"><rect x="1" y="1" width="370" height="150" rx="15"/></clipPath>')
            clips.append(f'<clipPath id="{clip_id}"><rect x="12" y="26" width="132" height="100" rx="10"/></clipPath>')
            thumb_svg = (
                f'<image href="{thumb_uri}" x="12" y="26" width="132" height="100" preserveAspectRatio="xMidYMid slice" clip-path="url(#{clip_id})"/>'
                if thumb_uri
                else f'<rect x="12" y="26" width="132" height="100" rx="10" fill="{THEME["bg"]}"/>'
            )
            cards.append(
                f'<a href="{esc(p_link)}" target="_blank">'
                f'<g transform="translate({cx}, {cy})">'
                f'<g class="action-btn">'
                f'<rect width="372" height="152" rx="16" fill="{THEME["surface"]}" stroke="{accent}" stroke-opacity="0.72" stroke-width="1.6"/>'
                f'<g clip-path="url(#{card_clip_id})">'
                f'{thumb_svg}'
                f'<rect x="156" y="26" width="28" height="4" rx="2" fill="{accent}"/>'
                f'{title_svg}'
                f'{desc_svg}'
                f'</g>'
                f'</g></g></a>'
            )
        return clips, "\n        ".join(cards)

    clips_s2, latest_projects_s2 = build_project_slide_cards(projects[:4], 0)
    clips_s3, latest_projects_s3 = build_project_slide_cards(projects[4:8], 4)
    proj_clips_svg = "\n    ".join(clips_s2 + clips_s3)

    # Social icons in header (bigger 44x44 for 16:9 readability)
    header_socials = [
        ("linkedin", linkedin_url, "LinkedIn", THEME["blue"]),
        ("x", x_url, "X", THEME["ink"]),
        ("instagram", ig_url, "Instagram", THEME["coral"]),
        ("behance", be_url, "Behance", THEME["purple"]),
        ("youtube", yt_url, "YouTube", THEME["orange"]),
        ("globe", website_url, "Website", THEME["green"]),
        ("mail", f"mailto:{email}", "Email", THEME["blue"]),
    ]
    social_svg = "\n        ".join(
        render_social_icon_btn(472 + i * 54, 466, u, k, lbl, col, size=44)
        for i, (k, u, lbl, col) in enumerate(header_socials)
    )

    # Build clickable colored marquee items with exact pixel-matched seamless loop!
    mq_palette = [
        THEME["orange"],
        THEME["amber"],
        THEME["coral"],
        THEME["pink"],
        THEME["purple"],
        THEME["indigo"],
        THEME["blue"],
        THEME["teal"],
        THEME["green"],
    ]
    mq_base = projects[:10]
    mq_sep = "\u00a0\u00a0|\u00a0\u00a0"
    mq_parts: list[str] = []
    mq_chars = 0
    for idx, p in enumerate(mq_base):
        col = mq_palette[idx % len(mq_palette)]
        p_link = esc(p["link"] or website_url)
        p_name = p["name"]
        mq_parts.append(f'<a href="{p_link}" target="_blank" class="mq-link"><tspan fill="{col}">{esc(p_name)}</tspan></a>')
        mq_parts.append(f'<tspan fill="#334155">{mq_sep}</tspan>')
        mq_chars += len(p_name) + len(mq_sep)
    marquee_copy_svg = "".join(mq_parts)
    # Exact monospace char width at font-size 16 (matching typewriter ratio 10.22 / 17 * 16 = 9.62)
    mq_loop_px = round(mq_chars * 9.62, 1)
    mq_dur_s = max(24, round(mq_loop_px / 68))
    mq_x2 = round(68 + mq_loop_px, 1)
    matrix_rain_header = build_matrix_rain(1280, 720, columns=26, seed_offset=2)

    bg = THEME["bg"]
    surf = THEME["surface"]
    bdr = THEME["border"]
    ink = THEME["ink"]
    muted = THEME["muted"]
    dink = THEME["dark_ink"]
    c_orange = THEME["orange"]
    c_coral = THEME["coral"]
    c_purple = THEME["purple"]
    c_blue = THEME["blue"]
    c_green = THEME["green"]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1280 720" width="100%" role="img" aria-label="{esc(name)}">
  <title>{esc(name)}</title>
  <desc>{esc(raw_bio)}</desc>
  <defs>
    <clipPath id="outerClip"><rect x="0" y="0" width="1280" height="720" rx="24"/></clipPath>
    <clipPath id="spriteClip"><rect x="46" y="100" width="392" height="420" rx="26"/></clipPath>
    <clipPath id="wristClip"><rect x="46" y="100" width="392" height="{wrist_y - 100:.0f}"/></clipPath>
    <clipPath id="htLogoClip"><circle cx="22" cy="22" r="19"/></clipPath>
    <clipPath id="tickerClip"><rect x="46" y="628" width="1188" height="52" rx="14"/></clipPath>
    <clipPath id="panelClip"><rect x="458" y="42" width="790" height="560"/></clipPath>
    {proj_clips_svg}
    {tw_clips_svg}

    <linearGradient id="accentBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{c_orange}"/>
      <stop offset="16%" stop-color="{THEME['amber']}"/>
      <stop offset="32%" stop-color="{c_coral}"/>
      <stop offset="48%" stop-color="{THEME['pink']}"/>
      <stop offset="62%" stop-color="{c_purple}"/>
      <stop offset="76%" stop-color="{THEME['indigo']}"/>
      <stop offset="88%" stop-color="{c_blue}"/>
      <stop offset="94%" stop-color="{THEME['teal']}"/>
      <stop offset="100%" stop-color="{c_green}"/>
    </linearGradient>

    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="#94a3b8" stroke-opacity="0.06" stroke-width="0.8"/>
    </pattern>

    <style>
      @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&amp;display=swap');
      .sans {{ font-family: 'Poppins', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      a {{ cursor: pointer; text-decoration: none; }}

      @keyframes spriteIdle {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-4px); }}
      }}
      @keyframes waveHand {{
        0%, 100% {{ transform: rotate(-6deg); }}
        25% {{ transform: rotate(9deg); }}
        50% {{ transform: rotate(-5deg); }}
        75% {{ transform: rotate(10deg); }}
      }}
      /* Natural both-eyes blink (no wink) */
      @keyframes blinkBoth {{
        0%, 42%, 47%, 90%, 95%, 100% {{ opacity: 0; }}
        43.5%, 45.5%, 91.5%, 93.5% {{ opacity: 1; }}
      }}
      @keyframes marquee {{
        0% {{ transform: translateX(0px); }}
        100% {{ transform: translateX(-{mq_loop_px:.1f}px); }}
      }}
      @keyframes blinkCursor {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      @keyframes eqA {{ 0%, 100% {{ transform: scaleY(0.5); }} 50% {{ transform: scaleY(1); }} }}
      @keyframes eqB {{ 0%, 100% {{ transform: scaleY(0.95); }} 50% {{ transform: scaleY(0.4); }} }}
      @keyframes eqC {{ 0%, 100% {{ transform: scaleY(0.35); }} 50% {{ transform: scaleY(0.92); }} }}

      @keyframes matrixFall {{
        0% {{ transform: translateY(-220px); opacity: 0; }}
        15% {{ opacity: 1; }}
        85% {{ opacity: 1; }}
        100% {{ transform: translateY(740px); opacity: 0; }}
      }}
      /* True horizontal SLIDE carousel transitions (no fade!) */
      @keyframes slide1 {{
        0%, 29% {{ transform: translateX(0px); pointer-events: auto; }}
        33%, 95% {{ transform: translateX(-860px); pointer-events: none; }}
        96% {{ transform: translateX(860px); pointer-events: none; }}
        100% {{ transform: translateX(0px); pointer-events: auto; }}
      }}
      @keyframes slide2 {{
        0%, 29% {{ transform: translateX(860px); pointer-events: none; }}
        33%, 62% {{ transform: translateX(0px); pointer-events: auto; }}
        66%, 100% {{ transform: translateX(-860px); pointer-events: none; }}
      }}
      @keyframes slide3 {{
        0%, 62% {{ transform: translateX(860px); pointer-events: none; }}
        66%, 95% {{ transform: translateX(0px); pointer-events: auto; }}
        100% {{ transform: translateX(-860px); pointer-events: none; }}
      }}
      @keyframes ind1 {{ 0%, 29% {{ fill: {c_orange}; }} 33%, 95% {{ fill: {bdr}; }} 100% {{ fill: {c_orange}; }} }}
      @keyframes ind2 {{ 0%, 29% {{ fill: {bdr}; }} 33%, 62% {{ fill: {c_blue}; }} 66%, 100% {{ fill: {bdr}; }} }}
      @keyframes ind3 {{ 0%, 62% {{ fill: {bdr}; }} 66%, 95% {{ fill: {THEME['teal']}; }} 100% {{ fill: {bdr}; }} }}

      .slide-1 {{ animation: slide1 21s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}
      .slide-2 {{ animation: slide2 21s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}
      .slide-3 {{ animation: slide3 21s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}
      .dot-ind-1 {{ animation: ind1 21s ease-in-out infinite; }}
      .dot-ind-2 {{ animation: ind2 21s ease-in-out infinite; }}
      .dot-ind-3 {{ animation: ind3 21s ease-in-out infinite; }}

      /* Clickable slide switching via pure SVG :target */
      .slide-dot-btn {{ cursor: pointer; }}
      .slide-dot-btn:hover .dot-visual {{ filter: brightness(1.35); }}
      #slide1:target, #slide2:target, #slide3:target {{ animation: none !important; transform: translateX(0px) !important; pointer-events: auto !important; }}
      #slide1:target ~ .slide-2, #slide1:target ~ .slide-3 {{ animation: none !important; transform: translateX(860px) !important; pointer-events: none !important; }}
      #slide2:target ~ .slide-3 {{ animation: none !important; transform: translateX(860px) !important; pointer-events: none !important; }}
      #slide1:target ~ #slide-nav .dot-ind-1 {{ animation: none !important; fill: {c_orange} !important; }}
      #slide1:target ~ #slide-nav .dot-ind-2, #slide1:target ~ #slide-nav .dot-ind-3 {{ animation: none !important; fill: {bdr} !important; }}
      #slide2:target ~ #slide-nav .dot-ind-2 {{ animation: none !important; fill: {c_blue} !important; }}
      #slide2:target ~ #slide-nav .dot-ind-1, #slide2:target ~ #slide-nav .dot-ind-3 {{ animation: none !important; fill: {bdr} !important; }}
      #slide3:target ~ #slide-nav .dot-ind-3 {{ animation: none !important; fill: {THEME['teal']} !important; }}
      #slide3:target ~ #slide-nav .dot-ind-1, #slide3:target ~ #slide-nav .dot-ind-2 {{ animation: none !important; fill: {bdr} !important; }}
      #content:has(#slide2:target) .slide-1,
      #content:has(#slide3:target) .slide-1,
      #content:has(#slide3:target) .slide-2 {{ animation: none !important; transform: translateX(-860px) !important; pointer-events: none !important; }}

      /* After-Effects-style Trim Path motion graphics */
      @keyframes trimOuter {{
        from {{ stroke-dashoffset: 4000; }}
        to {{ stroke-dashoffset: 0; }}
      }}
      @keyframes trimPortrait {{
        from {{ stroke-dashoffset: 1620; }}
        to {{ stroke-dashoffset: 0; }}
      }}
      @keyframes trimTrace {{
        0% {{ stroke-dashoffset: 220; opacity: 0.25; }}
        50% {{ opacity: 0.9; }}
        100% {{ stroke-dashoffset: 0; opacity: 0.25; }}
      }}
      @keyframes trimTri {{
        0%, 100% {{ stroke-dashoffset: 620; }}
        50% {{ stroke-dashoffset: 0; }}
      }}

      .trim-outer {{ stroke-dasharray: 460 3540; animation: trimOuter 10s linear infinite; }}
      .trim-portrait {{ stroke-dasharray: 220 1400; animation: trimPortrait 6.5s linear infinite; }}
      .trim-trace {{ stroke-dasharray: 44 176; animation: trimTrace 4.2s linear infinite; }}
      .trim-tri {{ stroke-dasharray: 180 440; animation: trimTri 9s ease-in-out infinite; }}

      .matrix-col {{ animation: matrixFall linear infinite; }}
      .type-cursor {{ animation: blinkCursor 0.9s steps(1) infinite; }}

      @keyframes poseNamaste {{
        0%, 28% {{ opacity: 1; }}
        50%, 78% {{ opacity: 0; }}
        100% {{ opacity: 1; }}
      }}
      @keyframes poseWave {{
        0%, 28% {{ opacity: 0; }}
        50%, 78% {{ opacity: 1; }}
        100% {{ opacity: 0; }}
      }}
      .pose-namaste {{ animation: poseNamaste 10s cubic-bezier(0.45, 0, 0.55, 1) infinite; }}
      .pose-wave {{ animation: poseWave 10s cubic-bezier(0.45, 0, 0.55, 1) infinite; }}

      .sprite-float {{ animation: spriteIdle 2.2s steps(2, end) infinite; }}
      .wave-arm {{ transform-origin: 0px 0px; animation: waveHand 1.6s ease-in-out infinite; }}
      .blink-overlay {{ animation: blinkBoth 5.8s steps(1) infinite; }}
      .ticker-track {{ animation: marquee {mq_dur_s}s linear infinite; }}
      .ticker-box:hover .ticker-track {{ animation-play-state: paused; }}
      .ticker-box:hover .ticker-border {{ stroke: {c_green}; stroke-width: 1.5; }}
      .mq-link {{ cursor: pointer; transition: fill 0.18s ease, filter 0.18s ease; }}
      .mq-link:hover {{ text-decoration: underline; }}
      .mq-link:hover tspan {{ fill: {c_green} !important; }}
      .eq1 {{ transform-origin: 0px 28px; animation: eqA 1.8s steps(3) infinite; }}
      .eq2 {{ transform-origin: 0px 28px; animation: eqB 2.1s steps(3) infinite; }}
      .eq3 {{ transform-origin: 0px 28px; animation: eqC 1.6s steps(3) infinite; }}
      .eq4 {{ transform-origin: 0px 28px; animation: eqA 2.3s steps(3) infinite 0.2s; }}
      .eq5 {{ transform-origin: 0px 28px; animation: eqB 1.9s steps(3) infinite 0.1s; }}

      /* Hover rules ALWAYS on inner elements without transform attributes */
      .sprite-card {{ transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1); transform-origin: 242px 310px; }}
      .sprite-card:hover {{ transform: scale(1.02); }}
      .sprite-card:hover .sprite-frame {{ stroke: {c_blue}; stroke-width: 2.6; }}

      .metric-col {{ transition: transform 0.2s ease; }}
      .metric-col:hover {{ transform: translateY(-3px); }}

      .social-btn {{ transition: transform 0.2s ease; }}
      .social-btn:hover {{ transform: translateY(-3px); }}
      .social-btn:hover .s-ring {{ opacity: 1; }}
      .social-btn:hover .s-bg {{ fill: {THEME['surface_hover']}; }}

      .action-btn {{ transition: transform 0.2s ease, opacity 0.2s ease; }}
      .action-btn:hover {{ transform: translateY(-2px); opacity: 0.9; }}

      .ht-badge {{ transition: transform 0.3s ease; transform-origin: 22px 22px; }}
      .ht-badge:hover {{ transform: rotate(-10deg) scale(1.08); }}
    </style>
  </defs>

  <g clip-path="url(#outerClip)">
    <rect width="1280" height="720" fill="{bg}"/>
    <rect width="1280" height="720" fill="url(#grid)"/>

    <!-- Subtle Matrix falling code rain -->
    <g pointer-events="none">
      {matrix_rain_header}
    </g>

    <rect x="0" y="0" width="1280" height="6" fill="url(#accentBar)"/>

    <!-- Left: Pure SVG 64-bit Character (16:9 larger 392x420 frame) -->
    <g class="sprite-card">
      <g clip-path="url(#spriteClip)">
        <rect x="46" y="100" width="392" height="420" fill="#0d1424"/>

        <g class="sprite-float" shape-rendering="crispEdges">
          <!-- Frame A: Namaste (transparent bg removed) -->
          <g class="pose-namaste">
            {sprite_namaste_rects}
          </g>

          <!-- Frame B: Open-palm Waving (wrist clipped cleanly inside navy sleeve cuff!) -->
          <g class="pose-wave">
            {sprite_wave_body}
            <g clip-path="url(#wristClip)">
              <g transform="translate({wrist_x:.0f}, {wrist_y:.0f})">
                <g class="wave-arm">
                  {sprite_wave_hand}
                </g>
              </g>
            </g>
          </g>

          <!-- Natural both-eyes blink (aligned to sprite eyelids, zero wink) -->
          <g class="blink-overlay">
            <rect x="{lx}" y="{ly}" width="{eye_w}" height="{eye_h - 3}" fill="#d0946d"/>
            <rect x="{lx}" y="{ly + eye_h - 3}" width="{eye_w}" height="3" fill="#231712"/>
            <rect x="{rx}" y="{ly}" width="{eye_w}" height="{eye_h - 3}" fill="#ad714e"/>
            <rect x="{rx}" y="{ly + eye_h - 3}" width="{eye_w}" height="3" fill="#1e120e"/>
          </g>
        </g>
      </g>

      <rect class="sprite-frame" x="46" y="100" width="392" height="420" rx="26" fill="none" stroke="{bdr}" stroke-width="2"/>
      <rect class="trim-portrait" x="46" y="100" width="392" height="420" rx="26" fill="none" stroke="url(#accentBar)" stroke-width="2.6" pointer-events="none"/>
      <a href="{esc(website_url)}" target="_blank">
        <g transform="translate(142, 536) scale(0.72)">
          <g class="ht-badge">
            {render_ht_logo_svg()}
          </g>
        </g>
      </a>
      <text x="184" y="558" text-anchor="start" class="mono" font-size="16" font-weight="700" fill="{muted}">@{esc(login)}</text>
    </g>

    <line x1="454" y1="84" x2="454" y2="594" stroke="{bdr}" stroke-width="1"/>

    <!-- Right: Clipped Multi-Slide Pure-SVG Carousel (16:9 large readable type!) -->
    <g id="content" clip-path="url(#panelClip)">
      <!-- ==================== SLIDE 1: PROFILE & LIVE METRICS ==================== -->
      <g id="slide1" class="slide-1">
        <a href="{esc(website_url)}" target="_blank">
          <text x="472" y="142" class="sans" font-size="72" font-weight="800" fill="{ink}" letter-spacing="-2">Harsh Trivedi</text>
        </a>

        <rect x="472" y="162" width="264" height="5" rx="2.5" fill="url(#accentBar)"/>

        <text x="472" y="204" class="sans" font-size="24" font-weight="600" fill="{c_coral}">{esc(tagline)}</text>
        <text x="472" y="242" class="sans" font-size="18" fill="{muted}">{esc(bio_l1)}</text>
        <text x="472" y="268" class="sans" font-size="18" fill="{muted}">{esc(bio_l2)}</text>

        <line x1="472" y1="296" x2="1232" y2="296" stroke="{bdr}" stroke-width="1"/>

        <g class="metric-col">
          <rect x="472" y="295" width="48" height="4" fill="{c_orange}"/>
          <text x="472" y="330" class="sans" font-size="14" font-weight="700" fill="{muted}" letter-spacing="0.5">PUBLIC REPOS</text>
          <text x="472" y="384" class="sans" font-size="52" font-weight="800" fill="{ink}">{public_repos}</text>
        </g>

        <line x1="660" y1="312" x2="660" y2="390" stroke="{bdr}" stroke-width="1"/>

        <g class="metric-col">
          <rect x="680" y="295" width="48" height="4" fill="{c_purple}"/>
          <text x="680" y="330" class="sans" font-size="14" font-weight="700" fill="{muted}" letter-spacing="0.5">FOLLOWERS</text>
          <text x="680" y="384" class="sans" font-size="52" font-weight="800" fill="{ink}">{followers}</text>
        </g>

        <line x1="850" y1="312" x2="850" y2="390" stroke="{bdr}" stroke-width="1"/>

        <g class="metric-col">
          <rect x="870" y="295" width="48" height="4" fill="{c_blue}"/>
          <text x="870" y="330" class="sans" font-size="14" font-weight="700" fill="{muted}" letter-spacing="0.5">FOLLOWING</text>
          <text x="870" y="384" class="sans" font-size="52" font-weight="800" fill="{ink}">{following}</text>
        </g>

        <line x1="1040" y1="312" x2="1040" y2="390" stroke="{bdr}" stroke-width="1"/>

        <a href="{esc(website_url)}/projects" target="_blank">
          <g class="metric-col">
            <rect x="1060" y="295" width="48" height="4" fill="{c_green}"/>
            <text x="1060" y="330" class="sans" font-size="14" font-weight="700" fill="{muted}" letter-spacing="0.5">PROJECTS</text>
            <text x="1060" y="384" class="sans" font-size="52" font-weight="800" fill="{ink}">{len(projects)}</text>
          </g>
        </a>

        <line x1="472" y1="406" x2="1232" y2="406" stroke="{bdr}" stroke-width="1"/>

        <!-- Exact monospace synced typewriter animation (bigger 17px!) -->
        <g class="mono" font-size="17" font-weight="600">
          <text x="472" y="438" fill="{c_blue}">&lt;/&gt;</text>
          <text x="516" y="438" fill="{c_green}" clip-path="url(#typeClip1)">{esc(tw_lines[0][0])}</text>
          <text x="516" y="438" fill="{c_blue}" clip-path="url(#typeClip2)">{esc(tw_lines[1][0])}</text>
          <text x="516" y="438" fill="{c_coral}" clip-path="url(#typeClip3)">{esc(tw_lines[2][0])}</text>
          <text x="516" y="438" fill="{c_purple}" clip-path="url(#typeClip4)">{esc(tw_lines[3][0])}</text>
          <rect class="type-cursor" x="{tw_x0:.0f}" y="423" width="9" height="19" rx="1.5" fill="{c_orange}">
            <animate attributeName="x" values="{tw_cursor_values}" keyTimes="{tw_cursor_keys}" dur="16s" repeatCount="indefinite"/>
          </rect>
        </g>

        <g id="header-socials">
          {social_svg}
        </g>

        <g class="sans" font-size="15" font-weight="700">
          <a href="{esc(website_url)}" target="_blank">
            <g transform="translate(866, 466)">
              <g class="action-btn">
                <rect width="176" height="44" rx="12" fill="{c_orange}"/>
                <text x="88" y="28" text-anchor="middle" fill="#ffffff">{esc(website_label)}</text>
              </g>
            </g>
          </a>
          <a href="{esc(blog_url)}" target="_blank">
            <g transform="translate(1056, 466)">
              <g class="action-btn">
                <rect width="176" height="44" rx="12" fill="{c_green}"/>
                <text x="88" y="28" text-anchor="middle" fill="{dink}">{esc(blog_label)}</text>
              </g>
            </g>
          </a>
        </g>

        <g transform="translate(472, 534)">
          <rect class="eq1" x="0" y="0" width="7" height="28" fill="{c_orange}" shape-rendering="crispEdges"/>
          <rect class="eq2" x="12" y="0" width="7" height="28" fill="{c_coral}" shape-rendering="crispEdges"/>
          <rect class="eq3" x="24" y="0" width="7" height="28" fill="{c_purple}" shape-rendering="crispEdges"/>
          <rect class="eq4" x="36" y="0" width="7" height="28" fill="{c_blue}" shape-rendering="crispEdges"/>
          <rect class="eq5" x="48" y="0" width="7" height="28" fill="{c_green}" shape-rendering="crispEdges"/>
        </g>
        <text x="544" y="555" class="sans" font-size="17" fill="{muted}">Web apps, WordPress plugins, browser extensions, and design.</text>
      </g>

      <!-- ==================== SLIDE 2: LATEST PROJECTS (1-4) ==================== -->
      <g id="slide2" class="slide-2">
        <text x="472" y="132" class="sans" font-size="48" font-weight="800" fill="{ink}" letter-spacing="-1.2">Latest Projects</text>
        <rect x="472" y="148" width="190" height="5" rx="2.5" fill="{c_blue}"/>
        <text x="472" y="182" class="sans" font-size="17.5" fill="{muted}">Recent builds, web apps, plugins, and open source utilities.</text>

        {latest_projects_s2}

        <a href="{esc(website_url)}/projects" target="_blank">
          <text x="472" y="576" class="mono" font-size="15.5" fill="{c_blue}" text-decoration="underline">{len(projects)} total projects   |   Explore more at {esc(website_label)}/projects</text>
        </a>
      </g>

      <!-- ==================== SLIDE 3: MORE PROJECTS (5-8) ==================== -->
      <g id="slide3" class="slide-3">
        <text x="472" y="132" class="sans" font-size="48" font-weight="800" fill="{ink}" letter-spacing="-1.2">More Projects</text>
        <rect x="472" y="148" width="190" height="5" rx="2.5" fill="{THEME['teal']}"/>
        <text x="472" y="182" class="sans" font-size="17.5" fill="{muted}">Extensions, themes, tools, and creative web experiments.</text>

        {latest_projects_s3}

        <a href="{esc(website_url)}/projects" target="_blank">
          <text x="472" y="576" class="mono" font-size="15.5" fill="{THEME['teal']}" text-decoration="underline">Browse full gallery at {esc(website_label)}/projects</text>
        </a>
      </g>

      <!-- Clickable slide indicator pills -->
      <g id="slide-nav" transform="translate(1152, 96)">
        <a href="#slide1" aria-label="Slide 1: Profile">
          <g class="slide-dot-btn">
            <rect x="0" y="0" width="26" height="24" fill="transparent"/>
            <rect class="dot-visual dot-ind-1" x="3" y="9" width="20" height="6" rx="3" fill="{c_orange}"/>
          </g>
        </a>
        <a href="#slide2" aria-label="Slide 2: Latest Projects">
          <g class="slide-dot-btn">
            <rect x="28" y="0" width="26" height="24" fill="transparent"/>
            <rect class="dot-visual dot-ind-2" x="31" y="9" width="20" height="6" rx="3" fill="{bdr}"/>
          </g>
        </a>
        <a href="#slide3" aria-label="Slide 3: More Projects">
          <g class="slide-dot-btn">
            <rect x="56" y="0" width="26" height="24" fill="transparent"/>
            <rect class="dot-visual dot-ind-3" x="59" y="9" width="20" height="6" rx="3" fill="{bdr}"/>
          </g>
        </a>
      </g>
    </g>

    <g class="ticker-box">
      <rect class="ticker-border" x="46" y="628" width="1188" height="52" rx="14" fill="{surf}" stroke="{bdr}" stroke-width="1.2"/>
      <g clip-path="url(#tickerClip)">
        <g class="ticker-track">
          <text x="68" y="660" class="mono" font-size="16" font-weight="600">{marquee_copy_svg}</text>
          <text x="{mq_x2:.1f}" y="660" class="mono" font-size="16" font-weight="600">{marquee_copy_svg}</text>
        </g>
      </g>
    </g>

    <rect x="1" y="1" width="1278" height="718" rx="24" fill="none" stroke="{bdr}" stroke-width="1.5"/>
    <rect class="trim-outer" x="1" y="1" width="1278" height="718" rx="24" fill="none" stroke="url(#accentBar)" stroke-width="2.8" pointer-events="none"/>
  </g>
</svg>
'''


def generate_footer_cover_svg(
    data: dict[str, Any],
    cover_data_uri: str,
    logo_data_uri: str,
) -> str:
    gh = data["github"]
    owner = data["owner"]
    socials = owner.get("socials", {}) or {}
    profile = data["portfolio"].get("profile", {})

    name = clean_dashes(str(gh.get("name") or owner.get("name") or "Harsh Trivedi"))
    login = str(gh.get("login") or "harsh98trivedi")
    gh_url = str(gh.get("html_url") or f"https://github.com/{login}")
    website = str(gh.get("blog") or profile.get("website") or "https://harshtrivedi.in").strip()
    if website and not website.startswith("http"):
        website = "https://" + website
    linkedin = str(socials.get("linkedin") or "https://linkedin.com/in/harsh98trivedi")
    x_url = str(socials.get("twitter") or "https://x.com/harsh98trivedi")
    ig_url = str(socials.get("instagram") or "https://instagram.com/harsh98trivedi")
    behance = str(socials.get("behance") or "https://behance.net/harsh98trivedi")
    yt_url = str(socials.get("youtube") or "https://youtube.com/@harsh98trivedi")
    blog = str(profile.get("blog") or "https://www.techetarian.com")
    email = str(profile.get("email") or owner.get("email") or "hi@harshtrivedi.in")

    footer_socials = [
        ("linkedin", linkedin, "LinkedIn", THEME["blue"]),
        ("x", x_url, "X", THEME["ink"]),
        ("instagram", ig_url, "Instagram", THEME["coral"]),
        ("behance", behance, "Behance", THEME["purple"]),
        ("youtube", yt_url, "YouTube", THEME["orange"]),
        ("github", gh_url, "GitHub", THEME["green"]),
        ("mail", f"mailto:{email}", "Email", THEME["blue"]),
    ]
    footer_social_svg = "\n      ".join(
        render_social_icon_btn(640 + i * 44, 336, u, k, lbl, col, size=36)
        for i, (k, u, lbl, col) in enumerate(footer_socials)
    )
    matrix_rain_footer = build_matrix_rain(1260, 392, columns=22, seed_offset=9)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1260 392" width="100%" role="img" aria-label="{esc(name)} footer banner">
  <title>{esc(name)}</title>
  <defs>
    <clipPath id="fcClip"><rect x="0" y="0" width="1260" height="392" rx="20"/></clipPath>
    <clipPath id="htClip"><circle cx="22" cy="22" r="20"/></clipPath>
    <linearGradient id="accentRule" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{THEME['orange']}"/>
      <stop offset="18%" stop-color="{THEME['amber']}"/>
      <stop offset="36%" stop-color="{THEME['pink']}"/>
      <stop offset="56%" stop-color="{THEME['purple']}"/>
      <stop offset="74%" stop-color="{THEME['indigo']}"/>
      <stop offset="88%" stop-color="{THEME['teal']}"/>
      <stop offset="100%" stop-color="{THEME['green']}"/>
    </linearGradient>
    <linearGradient id="fadeDown" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#080b12" stop-opacity="0"/>
      <stop offset="100%" stop-color="#080b12" stop-opacity="0.9"/>
    </linearGradient>
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&amp;display=swap');
      .sans {{ font-family: 'Poppins', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      a {{ cursor: pointer; text-decoration: none; }}
      @keyframes matrixFallFooter {{
        0% {{ transform: translateY(-180px); opacity: 0; }}
        20% {{ opacity: 1; }}
        80% {{ opacity: 1; }}
        100% {{ transform: translateY(392px); opacity: 0; }}
      }}
      @keyframes trimFooterBorder {{
        from {{ stroke-dashoffset: 3300; }}
        to {{ stroke-dashoffset: 0; }}
      }}
      @keyframes trimFooterLine {{
        0% {{ stroke-dashoffset: 1260; }}
        100% {{ stroke-dashoffset: 0; }}
      }}
      .f-trim-border {{ stroke-dasharray: 380 2920; animation: trimFooterBorder 9.5s linear infinite; }}
      .f-trim-line {{ stroke-dasharray: 220 1040; animation: trimFooterLine 5.5s linear infinite; }}
      .matrix-col {{ animation: matrixFallFooter linear infinite; }}

      /* Rich footer SVG :hover effects */
      .footer-img {{
        transition: transform 0.55s cubic-bezier(0.22, 1, 0.36, 1), filter 0.35s ease;
        transform-origin: 630px 158px;
      }}
      .footer-root:hover .footer-img {{
        transform: scale(1.03);
        filter: brightness(1.08) saturate(1.1);
      }}
      .footer-root:hover .footer-border {{ stroke: {THEME['teal']}; stroke-width: 2; }}
      .footer-root:hover .f-trim-border {{ animation-duration: 4.5s; }}
      .footer-root:hover .f-trim-line {{ animation-duration: 2.6s; }}

      .social-btn {{ transition: transform 0.2s ease; }}
      .social-btn:hover {{ transform: translateY(-3px); }}
      .social-btn:hover .s-ring {{ opacity: 1; }}
      .social-btn:hover .s-bg {{ fill: {THEME['surface_hover']}; }}
      .fbtn {{ transition: transform 0.2s ease, filter 0.2s ease; }}
      .fbtn:hover {{ transform: translateY(-2px); filter: brightness(1.12); }}
      .flogo {{ transition: transform 0.3s ease; transform-origin: 22px 22px; }}
      .flogo:hover {{ transform: rotate(-10deg) scale(1.1); }}
    </style>
  </defs>

  <g class="footer-root" clip-path="url(#fcClip)">
    <rect width="1260" height="392" fill="{THEME['bg']}"/>

    <image class="footer-img" href="{cover_data_uri}" x="0" y="0" width="1260" height="315" preserveAspectRatio="xMidYMid slice"/>
    <!-- Subtle Matrix rain overlay -->
    <g pointer-events="none">
      {matrix_rain_footer}
    </g>
    <rect x="0" y="255" width="1260" height="60" fill="url(#fadeDown)"/>
    <rect x="0" y="313" width="1260" height="4" fill="url(#accentRule)"/>
    <line class="f-trim-line" x1="0" y1="315" x2="1260" y2="315" stroke="#ffffff" stroke-width="2" opacity="0.65" pointer-events="none"/>

    <rect x="0" y="317" width="1260" height="75" fill="{THEME['bg']}"/>

    <a href="{esc(website)}" target="_blank">
      <g transform="translate(30, 331)">
        <g class="flogo">
          {render_ht_logo_svg()}
        </g>
      </g>
    </a>

    <text x="88" y="349" class="sans" font-size="18" font-weight="700" fill="{THEME['ink']}">{esc(name)}</text>
    <text x="88" y="368" class="sans" font-size="12" fill="{THEME['muted']}">@{esc(login)}, inspired by imagination</text>

    <g id="footer-socials">
      {footer_social_svg}
    </g>

    <g class="sans" font-size="12" font-weight="700">
      <a href="{esc(website)}" target="_blank">
        <g transform="translate(962, 336)">
          <g class="fbtn">
            <rect width="126" height="36" rx="10" fill="{THEME['orange']}"/>
            <text x="63" y="22" text-anchor="middle" fill="#ffffff">Portfolio</text>
          </g>
        </g>
      </a>
      <a href="{esc(blog)}" target="_blank">
        <g transform="translate(1100, 336)">
          <g class="fbtn">
            <rect width="128" height="36" rx="10" fill="{THEME['green']}"/>
            <text x="64" y="22" text-anchor="middle" fill="{THEME['dark_ink']}">Techetarian</text>
          </g>
        </g>
      </a>
    </g>

    <rect class="footer-border" x="1" y="1" width="1258" height="390" rx="20" fill="none" stroke="{THEME['border']}" stroke-width="1.4"/>
    <rect class="f-trim-border" x="1" y="1" width="1258" height="390" rx="20" fill="none" stroke="url(#accentRule)" stroke-width="2.5" pointer-events="none"/>
  </g>
</svg>
'''


def render_projects_table(items: list[dict]) -> str:
    lines = ['<table width="100%" style="table-layout: fixed;">']
    for i in range(0, len(items), 2):
        pair = items[i : i + 2]
        lines.append("  <tr>")
        for p in pair:
            name = esc(p["name"])
            link = esc(p["link"] or "#")
            img = esc(p["image"])
            desc = esc(first_sentence(p["description"], 130))
            img_tag = (
                f'        <img src="{img}" style="width:100%;aspect-ratio:2/1;object-fit:cover;border-radius:10px;" alt="{name}" />\n'
                if img
                else ""
            )
            lines.append(
                '    <td width="50%" align="center" valign="top">\n'
                f'      <a href="{link}">\n'
                f"{img_tag}"
                f'        <br /><strong>{name}</strong>\n'
                f"      </a><br/><sub>{desc}</sub>\n"
                "    </td>"
            )
        if len(pair) == 1:
            lines.append('    <td width="50%" align="center" valign="top"></td>')
        lines.append("  </tr>")
    lines.append("</table>")
    return "\n".join(lines)


def generate_readme(
    data: dict[str, Any],
    projects: list[dict],
    volunteering: list[dict],
    articles: list[dict],
) -> str:
    gh = data["github"]
    owner = data["owner"]
    portfolio = data["portfolio"]
    profile = portfolio.get("profile", {})
    socials_owner = owner.get("socials", {}) or {}
    socials_api = profile.get("same_as", {}) or {}
    experience = portfolio.get("experience", []) or []
    certifications = portfolio.get("certifications", []) or []
    education = portfolio.get("education", []) or []

    name = clean_dashes(str(gh.get("name") or profile.get("name") or owner.get("name") or "Harsh Trivedi"))
    handle = str(gh.get("login") or profile.get("handle") or "harsh98trivedi")
    title = clean_dashes(str(profile.get("title") or "Enterprise Solutions Engineer and Web Developer"))
    email = str(profile.get("email") or owner.get("email") or "hi@harshtrivedi.in")
    website = str(gh.get("blog") or profile.get("website") or "https://harshtrivedi.in/").strip()
    if website and not website.startswith("http"):
        website = "https://" + website
    blog = str(profile.get("blog") or "https://www.techetarian.com")
    location = str(gh.get("location") or profile.get("location") or owner.get("location") or "India")
    github_url = gh.get("html_url") or socials_owner.get("github") or f"https://github.com/{handle}"

    linkedin_url = socials_owner.get("linkedin") or socials_api.get("linkedin") or "https://www.linkedin.com/in/harsh98trivedi"
    x_url = socials_owner.get("twitter") or socials_api.get("twitter") or "https://x.com/harsh98trivedi"
    instagram_url = socials_owner.get("instagram") or socials_api.get("instagram") or "https://www.instagram.com/harsh98trivedi/"
    facebook_url = socials_api.get("facebook") or "https://www.facebook.com/harsh98trivedi/"
    behance_url = socials_owner.get("behance") or "https://www.behance.net/harsh98trivedi"
    youtube_url = socials_owner.get("youtube") or "https://youtube.com/@harsh98trivedi"

    summary = clean_dashes(
        str(profile.get("summary") or parse_for_agents_summary(data["for_agents_md"]) or owner.get("bio_long") or "").strip()
    )

    exp_blocks: list[str] = []
    for exp in experience:
        if not isinstance(exp, dict):
            continue
        role = clean_dashes(exp.get("role", ""))
        company = clean_dashes(exp.get("company", ""))
        if "liquidweb" in company.lower() or "liquid web" in company.lower():
            role = "WordPress Solutions Engineer"
        period = clean_dashes(exp.get("period", ""))
        loc = clean_dashes(exp.get("location", ""))
        loc_part = f", {loc}" if loc else ""
        lines = [f"### {company}: {role}\n<sub>{period}{loc_part}</sub>\n"]
        for h in exp.get("highlights", []) or []:
            lines.append(f"- {clean_dashes(h)}")
        exp_blocks.append("\n".join(lines))
    experience_md = "\n\n".join(exp_blocks)

    featured_html = render_projects_table(projects[:6])
    more_html = render_projects_table(projects[6:]) if len(projects) > 6 else ""

    # Large, clean 2-column visual card grid for Community & Volunteering
    vol_lines = ['<table width="100%" style="table-layout: fixed;">']
    for i in range(0, len(volunteering), 2):
        pair = volunteering[i : i + 2]
        vol_lines.append("  <tr>")
        for v in pair:
            if not isinstance(v, dict):
                continue
            v_title_raw = clean_dashes(v.get("title") or v.get("organization") or "Community role")
            v_period_raw = clean_dashes(str(v.get("period") or "").replace(",", ""))
            if "gdg" in v_title_raw.lower() or "google developers group" in v_title_raw.lower():
                v_period_raw = "Mar 2022 - Sep 2026"
            v_title = esc(v_title_raw)
            v_role = esc(clean_dashes(v.get("role") or ""))
            v_period = esc(v_period_raw)
            v_img = esc(v.get("image") or "")
            v_link = esc(v.get("link") or "#")
            v_desc = esc(first_sentence(v.get("description") or "", 145))
            img_tag = (
                f'        <img src="{v_img}" style="width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:10px;" alt="{v_title}" />\n'
                if v_img
                else ""
            )
            vol_lines.append(
                '    <td width="50%" align="center" valign="top">\n'
                f'      <a href="{v_link}" target="_blank" rel="noreferrer">\n'
                f"{img_tag}"
                f'        <br /><strong>{v_title}</strong>\n'
                f'      </a><br/><em>{v_role}</em> ({v_period})<br/><sub>{v_desc}</sub>\n'
                "    </td>"
            )
        if len(pair) == 1:
            vol_lines.append('    <td width="50%" align="center" valign="top"></td>')
        vol_lines.append("  </tr>")
    vol_lines.append("</table>")
    volunteering_md = "\n".join(vol_lines)

    # Articles sorted oldest to newest WITH published date
    article_rows = [
        f"| {md_esc(a['date'])} | [{md_esc(a['title'])}]({a['url']}) | {md_esc(a['read_time'])} |"
        for a in articles
    ]
    articles_md = "\n".join(article_rows)

    cert_rows = [
        f"| {md_esc(clean_dashes(c.get('name', '')))} | {md_esc(clean_dashes(c.get('issuer', '')))} | {md_esc(clean_dashes(c.get('date', '')))} |"
        for c in certifications
        if isinstance(c, dict)
    ]
    certifications_md = "\n".join(cert_rows)

    readme = f"""<div itemscope itemtype="https://schema.org/Person">
  <meta itemprop="name" content="{esc(name)}" />
  <meta itemprop="jobTitle" content="{esc(title)}" />
  <meta itemprop="url" content="{esc(website)}" />
  <meta itemprop="email" content="{esc(email)}" />
  <meta itemprop="addressCountry" content="{esc(location)}" />
  <meta itemprop="sameAs" content="{esc(linkedin_url)}" />
  <meta itemprop="sameAs" content="{esc(github_url)}" />
  <meta itemprop="sameAs" content="{esc(x_url)}" />
  <meta itemprop="sameAs" content="{esc(behance_url)}" />
  <meta itemprop="sameAs" content="https://profiles.wordpress.org/harsh98trivedi/" />
  <meta itemprop="sameAs" content="{esc(blog)}" />
  <meta itemprop="description" content="{esc(summary)}" />
</div>

<p align="center">
  <a href="{esc(website)}" target="_blank" rel="noreferrer">
    <img src="./assets/banner.svg" width="100%" alt="{esc(name)}" />
  </a>
</p>

<p align="center">
  <a href="{esc(github_url)}?tab=followers"><img src="./assets/badge-followers.svg" height="32" alt="Followers" /></a>&nbsp;&nbsp;
  <a href="{esc(github_url)}?tab=repositories"><img src="./assets/badge-repos.svg" height="32" alt="Public repos" /></a>&nbsp;&nbsp;
  <a href="{esc(website)}"><img src="./assets/badge-portfolio.svg" height="32" alt="Portfolio" /></a>&nbsp;&nbsp;
  <a href="{esc(blog)}"><img src="./assets/badge-blog.svg" height="32" alt="Blog" /></a>
</p>

<p align="center">
  <sub>
    <a href="#about">About</a> &nbsp;&nbsp;&nbsp;
    <a href="#tech-stack">Tech stack</a> &nbsp;&nbsp;&nbsp;
    <a href="#experience">Experience</a> &nbsp;&nbsp;&nbsp;
    <a href="#projects">Projects</a> &nbsp;&nbsp;&nbsp;
    <a href="#community-and-volunteering">Community</a> &nbsp;&nbsp;&nbsp;
    <a href="#writing">Writing</a> &nbsp;&nbsp;&nbsp;
    <a href="#certifications">Certifications</a>
  </sub>
</p>

---

<a id="about"></a>

## About

{summary}

I live in {location}, maintain open source WordPress plugins and browser utilities, and write technical guides on [techetarian.com]({blog}). On GitHub I have {gh.get('public_repos', len(projects))} public repositories, {gh.get('followers', 0)} followers, and {gh.get('following', 0)} following. You can reach me at [{email}](mailto:{email}) or visit [{website.replace('https://', '').rstrip('/')}]({website}).

<p align="center">
  <a href="{esc(linkedin_url)}" target="_blank" title="LinkedIn"><img src="https://skillicons.dev/icons?i=linkedin" width="38" height="38" alt="LinkedIn" /></a>&nbsp;
  <a href="{esc(x_url)}" target="_blank" title="X"><img src="https://raw.githubusercontent.com/edent/SuperTinyIcons/master/images/svg/x.svg" width="38" height="38" alt="X" /></a>&nbsp;
  <a href="{esc(instagram_url)}" target="_blank" title="Instagram"><img src="https://skillicons.dev/icons?i=instagram" width="38" height="38" alt="Instagram" /></a>&nbsp;
  <a href="{esc(facebook_url)}" target="_blank" title="Facebook"><img src="https://raw.githubusercontent.com/rahuldkjain/github-profile-readme-generator/master/src/images/icons/Social/facebook.svg" width="38" height="38" alt="Facebook" /></a>&nbsp;
  <a href="https://discordapp.com/users/3527" target="_blank" title="Discord"><img src="https://skillicons.dev/icons?i=discord" width="38" height="38" alt="Discord" /></a>&nbsp;
  <a href="{esc(behance_url)}" target="_blank" title="Behance"><img src="https://raw.githubusercontent.com/edent/SuperTinyIcons/master/images/svg/behance.svg" width="38" height="38" alt="Behance" /></a>&nbsp;
  <a href="{esc(youtube_url)}" target="_blank" title="YouTube"><img src="https://raw.githubusercontent.com/edent/SuperTinyIcons/master/images/svg/youtube.svg" width="38" height="38" alt="YouTube" /></a>&nbsp;
  <a href="{esc(github_url)}" target="_blank" title="GitHub"><img src="https://skillicons.dev/icons?i=github" width="38" height="38" alt="GitHub" /></a>
</p>

---

<a id="tech-stack"></a>

## Tech stack

| Area | Tools |
|:---|:---|
| Development | <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/html5/html5-original-wordmark.svg" alt="HTML5" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/css3/css3-original-wordmark.svg" alt="CSS3" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/javascript/javascript-original.svg" alt="JavaScript" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/typescript/typescript-original.svg" alt="TypeScript" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/react/react-original-wordmark.svg" alt="React" width="32" height="32"/> <img src="https://reactnative.dev/img/header_logo.svg" alt="React Native" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/nextjs/nextjs-original.svg" alt="Next.js" width="32" height="32"/> <img src="https://upload.wikimedia.org/wikipedia/commons/1/1b/Svelte_Logo.svg" alt="Svelte" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/vuejs/vuejs-original-wordmark.svg" alt="Vue.js" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/nodejs/nodejs-original-wordmark.svg" alt="Node.js" width="32" height="32"/> <img src="https://skillicons.dev/icons?i=express" alt="Express.js" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/php/php-original.svg" alt="PHP" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/rails/rails-original-wordmark.svg" alt="Rails" width="32" height="32"/> <img src="https://cdn.worldvectorlogo.com/logos/django.svg" alt="Django" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/dartlang/dartlang-icon.svg" alt="Dart" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/flutterio/flutterio-icon.svg" alt="Flutter" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/c/c-original.svg" alt="C" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/electron/electron-original.svg" alt="Electron" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/d3js/d3js-original.svg" alt="D3.js" width="32" height="32"/> |
| Styling | <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/bootstrap/bootstrap-original.svg" alt="Bootstrap" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/tailwindcss/tailwindcss-icon.svg" alt="Tailwind CSS" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/sass/sass-original.svg" alt="Sass" width="32" height="32"/> <img src="https://raw.githubusercontent.com/gilbarbara/logos/804dc257b59e144eaca5bc6ffd16949752c6f789/logos/bulma.svg" alt="Bulma" width="32" height="32"/> <img src="https://raw.githubusercontent.com/prplx/svg-logos/5585531d45d294869c4eaab4d7cf2e9c167710a9/svg/materialize.svg" alt="Materialize CSS" width="32" height="32"/> <img src="https://cdn.worldvectorlogo.com/logos/pug.svg" alt="Pug" width="32" height="32"/> |
| Databases and APIs | <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/mongodb/mongodb-original-wordmark.svg" alt="MongoDB" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/mysql/mysql-original-wordmark.svg" alt="MySQL" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/postgresql/postgresql-original-wordmark.svg" alt="PostgreSQL" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/redis/redis-original-wordmark.svg" alt="Redis" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/firebase/firebase-icon.svg" alt="Firebase" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/appwriteio/appwriteio-icon.svg" alt="Appwrite" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/graphql/graphql-icon.svg" alt="GraphQL" width="32" height="32"/> |
| Cloud and DevOps | <img src="https://www.vectorlogo.zone/logos/amazon_aws/amazon_aws-icon.svg" alt="AWS" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/google_cloud/google_cloud-icon.svg" alt="Google Cloud" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/docker/docker-original-wordmark.svg" alt="Docker" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/nginx/nginx-original.svg" alt="Nginx" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/heroku/heroku-icon.svg" alt="Heroku" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/grafana/grafana-icon.svg" alt="Grafana" width="32" height="32"/> |
| CMS and static sites | <img src="https://skillicons.dev/icons?i=wordpress" alt="WordPress" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/drupal/drupal-original.svg" alt="Drupal" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/shopify/shopify-icon.svg" alt="Shopify" width="32" height="32"/> <a href="https://www.emdashcms.dev/" target="_blank" rel="noreferrer"><img src="https://raw.githubusercontent.com/emdash-cms/emdash/main/docs/public/favicon.svg" alt="Emdash" width="32" height="32"/></a> <img src="https://www.vectorlogo.zone/logos/jekyllrb/jekyllrb-icon.svg" alt="Jekyll" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/hugo/hugo-original.svg" alt="Hugo" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/gatsbyjs/gatsbyjs-icon.svg" alt="Gatsby" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/ember/ember-original-wordmark.svg" alt="Ember.js" width="32" height="32"/> <img src="https://skillicons.dev/icons?i=webflow" alt="Webflow" width="32" height="32"/> |
| Testing and tools | <img src="https://raw.githubusercontent.com/detain/svg-logos/780f25886640cef088af994181646db2f6b1a3f8/svg/selenium-logo.svg" alt="Selenium" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/gulp/gulp-plain.svg" alt="Gulp" width="32" height="32"/> <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/redux/redux-original.svg" alt="Redux" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/tensorflow/tensorflow-icon.svg" alt="TensorFlow" width="32" height="32"/> <img src="https://skillicons.dev/icons?i=ubuntu" alt="Ubuntu" width="32" height="32"/> <img src="https://skillicons.dev/icons?i=git" alt="Git" width="32" height="32"/> <img src="https://skillicons.dev/icons?i=vscode" alt="VS Code" width="32" height="32"/> <img src="https://cdn.worldvectorlogo.com/logos/arduino-1.svg" alt="Arduino" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/ifttt/ifttt-ar21.svg" alt="IFTTT" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/zapier/zapier-icon.svg" alt="Zapier" width="32" height="32"/> |
| Design and media | <img src="https://skillicons.dev/icons?i=figma" alt="Figma" width="32" height="32"/> <img src="https://skillicons.dev/icons?i=ps" alt="Photoshop" width="32" height="32"/> <img src="https://upload.wikimedia.org/wikipedia/commons/thumb/b/b6/Adobe_Photoshop_Lightroom_CC_logo.svg/1280px-Adobe_Photoshop_Lightroom_CC_logo.svg.png?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=thumbnail&_=20200616120137" alt="Lightroom" width="32" height="32"/> <img src="https://skillicons.dev/icons?i=ai" alt="Illustrator" width="32" height="32"/> <img src="https://skillicons.dev/icons?i=xd" alt="XD" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/gimp/gimp-icon.svg" alt="Gimp" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/invisionapp/invisionapp-icon.svg" alt="InVision" width="32" height="32"/> <img src="https://www.vectorlogo.zone/logos/framer/framer-icon.svg" alt="Framer" width="32" height="32"/> <img src="https://skillicons.dev/icons?i=pr" alt="Premiere Pro" width="32" height="32"/> <img src="https://skillicons.dev/icons?i=ae" alt="After Effects" width="32" height="32"/> <img src="https://skillicons.dev/icons?i=au" alt="Audition" width="32" height="32"/> <img src="https://download.blender.org/branding/community/blender_community_badge_white.svg" alt="Blender" width="32" height="32"/> |

---

<a id="experience"></a>

## Experience

{experience_md}

---

<a id="projects"></a>

## Projects

{featured_html}

<details>
<summary>View all {len(projects)} projects</summary>
<br/>
{more_html}
</details>

---

<a id="community-and-volunteering"></a>

## Community and volunteering

{volunteering_md}

---

<a id="writing"></a>

## Writing

| Published | Article | Read time |
|:---|:---|:---|
{articles_md}

---

<a id="certifications"></a>

## Certifications

| Certification | Issuer | Issued |
|:---|:---|:---|
{certifications_md}

---

<p align="center">
  <a href="{esc(website)}" target="_blank" rel="noreferrer">
    <img src="./assets/footer-cover.svg" width="100%" alt="{esc(name)}" />
  </a>
</p>
"""
    return readme


def main() -> None:
    data = load_all_sources()
    gh = data["github"]
    portfolio = data["portfolio"]

    projects = merge_projects(data["projects_yml"], portfolio.get("projects", []))
    volunteering = data["volunteering_yml"] or portfolio.get("volunteering", [])
    articles = get_sorted_articles(portfolio, data["llms_txt"])

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    if COVER_SRC.exists():
        cover_data_uri = image_to_data_uri(COVER_SRC, size=(1260, 315), fmt="JPEG", quality=86)
    elif FOOTER_PATH.exists():
        existing_footer = FOOTER_PATH.read_text(encoding="utf-8")
        m_cover = re.search(r'href="(data:image/jpeg;base64,[^"]+)"', existing_footer)
        cover_data_uri = m_cover.group(1) if m_cover else ""
    else:
        cover_data_uri = ""

    followers = str(gh.get("followers") or portfolio.get("profile", {}).get("github_stats", {}).get("followers") or 0)
    public_repos = str(gh.get("public_repos") or portfolio.get("profile", {}).get("github_stats", {}).get("public_repos") or len(projects))
    write_badge_svg("badge-followers.svg", "Followers", followers, THEME["purple"], dark_value_text=False)
    write_badge_svg("badge-repos.svg", "Public repos", public_repos, THEME["orange"], dark_value_text=False)
    write_badge_svg("badge-portfolio.svg", "Portfolio", "harshtrivedi.in", THEME["blue"], dark_value_text=True)
    write_badge_svg("badge-blog.svg", "Blog", "techetarian.com", THEME["green"], dark_value_text=True)

    banner_svg = generate_banner_svg(data, projects, volunteering, articles, "")
    BANNER_PATH.write_text(banner_svg, encoding="utf-8")
    print(f"Wrote {BANNER_PATH} ({len(banner_svg):,} bytes)")

    footer_svg = generate_footer_cover_svg(data, cover_data_uri, "")
    FOOTER_PATH.write_text(footer_svg, encoding="utf-8")
    print(f"Wrote {FOOTER_PATH} ({len(footer_svg):,} bytes)")

    readme_md = generate_readme(data, projects, volunteering, articles)
    README_PATH.write_text(readme_md, encoding="utf-8")
    print(f"Wrote {README_PATH} ({len(readme_md):,} bytes)")


if __name__ == "__main__":
    main()
