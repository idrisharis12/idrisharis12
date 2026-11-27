#!/usr/bin/env python3
"""Generate static Blakie Dark Cyber (Omarchy OS) SVGs for the GitHub profile."""

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# Exact palette from ~/.config/omarchy/themes/blakie/colors.toml & hyprland.lua
PALETTE = {
    "bg": "#08080a",
    "dark_bg": "#040405",
    "darker_bg": "#000000",
    "light_bg": "#101216",
    "selection": "#141e2e",
    "muted": "#232d3f",
    "inactive": "#182234",
    "fg": "#e6edf3",
    "fg_light": "#94a3b8",
    "fg_dark": "#5c6b7e",
    "fg_bright": "#ffffff",
    "cyan": "#00f0ff",
    "bright_cyan": "#70f5ff",
    "blue": "#38bdf8",
    "bright_blue": "#60a5fa",
    "border_blue": "#0077ff",
    "green": "#00f59b",
    "bright_green": "#52ffb6",
    "yellow": "#ffd13b",
    "red": "#ff3864",
    "magenta": "#a855f7",
    "orange": "#ff7b24",
}

MONO_FONT = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', monospace"
SANS_FONT = "ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"


def shared_defs(extra: str = "") -> str:
    return f"""  <defs>
    <linearGradient id="hypr-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{PALETTE['cyan']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{PALETTE['border_blue']}" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="title-cyan" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#e0faff"/>
      <stop offset="55%" stop-color="{PALETTE['cyan']}"/>
      <stop offset="100%" stop-color="{PALETTE['border_blue']}"/>
    </linearGradient>
    <linearGradient id="horizon-fade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{PALETTE['cyan']}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{PALETTE['dark_bg']}" stop-opacity="0"/>
    </linearGradient>
    <filter id="cyan-glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <filter id="soft-glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="8" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
{extra}
  </defs>"""


def shared_styles() -> str:
    return f"""  <style>
    .mono {{ font-family: {MONO_FONT}; }}
    .sans {{ font-family: {SANS_FONT}; }}
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    @keyframes glowPulse {{
      0%, 100% {{ opacity: 0.30; }}
      50% {{ opacity: 0.55; }}
    }}
    .pulse-dot {{ animation: pulseDot 2.4s ease-in-out infinite; }}
    .glow-pulse {{ animation: glowPulse 4s ease-in-out infinite; }}
  </style>"""


def build_hero_banner() -> str:
    # Perspective synthwave grid matching ~/.config/omarchy/themes/blakie/preview.png
    grid_lines = []
    horizon_y = 294
    bottom_y = 400
    vp_x, vp_y = 600, 195
    for y in (294, 304, 317, 333, 352, 374, 398):
        opacity = 0.40 if y == 294 else 0.16
        grid_lines.append(
            f'      <line x1="0" y1="{y}" x2="1200" y2="{y}" '
            f'stroke="{PALETTE["cyan"]}" stroke-opacity="{opacity}" stroke-width="1"/>'
        )
    for x_top in range(-120, 1360, 60):
        # Project ray from vanishing point (vp_x, vp_y) through (x_top, horizon_y) to bottom_y
        dx = x_top - vp_x
        dy = horizon_y - vp_y
        scale = (bottom_y - vp_y) / dy
        x_bot = vp_x + dx * scale
        grid_lines.append(
            f'      <line x1="{x_top}" y1="{horizon_y}" x2="{x_bot:.1f}" y2="{bottom_y}" '
            f'stroke="{PALETTE["cyan"]}" stroke-opacity="0.16" stroke-width="1"/>'
        )
    grid_svg = "\n".join(grid_lines)

    # Top bar workspaces
    ws_items = []
    for idx in range(1, 6):
        wx = 16 + (idx - 1) * 26
        if idx == 1:
            ws_items.append(
                f'      <rect x="{wx}" y="6" width="20" height="20" rx="4" fill="{PALETTE["cyan"]}"/>\n'
                f'      <text x="{wx + 10}" y="20" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="{PALETTE["dark_bg"]}">1</text>'
            )
        else:
            ws_items.append(
                f'      <text x="{wx + 10}" y="20" text-anchor="middle" class="mono" font-size="11" font-weight="600" fill="{PALETTE["fg_dark"]}">{idx}</text>'
            )
    ws_svg = "\n".join(ws_items)

    # Hero pills
    pills = [
        ("Omarchy Linux", PALETTE["cyan"]),
        ("Hyprland", PALETTE["blue"]),
        ("Anarchy Security", PALETTE["red"]),
    ]
    pill_parts = []
    px = 96
    for label, color in pills:
        pw = round(len(label) * 7.6 + 24)
        pill_parts.append(
            f'    <rect x="{px}" y="264" width="{pw}" height="24" rx="6" fill="{PALETTE["selection"]}" stroke="{color}" stroke-opacity="0.75" stroke-width="1"/>\n'
            f'    <text x="{px + pw / 2:.1f}" y="280" text-anchor="middle" class="mono" font-size="11" font-weight="600" fill="{color}">{escape(label)}</text>'
        )
        px += pw + 10
    pills_svg = "\n".join(pill_parts)

    # 8-swatch bar from preview.png
    swatches = [
        (PALETTE["bg"], PALETTE["fg_dark"]),
        (PALETTE["cyan"], PALETTE["cyan"]),
        (PALETTE["blue"], PALETTE["blue"]),
        (PALETTE["green"], PALETTE["green"]),
        (PALETTE["yellow"], PALETTE["yellow"]),
        (PALETTE["red"], PALETTE["red"]),
        (PALETTE["magenta"], PALETTE["magenta"]),
        (PALETTE["fg"], PALETTE["fg"]),
    ]
    swatch_parts = []
    sx = 96
    for fill_c, stroke_c in swatches:
        swatch_parts.append(
            f'    <rect x="{sx}" y="308" width="34" height="20" rx="4" fill="{fill_c}" stroke="{stroke_c}" stroke-opacity="0.85" stroke-width="1"/>'
        )
        sx += 42
    swatches_svg = "\n".join(swatch_parts)

    # Fastfetch-style right pane rows
    rows = [
        ("OS:", "Omarchy Linux x86_64", PALETTE["fg"]),
        ("WM:", "Hyprland (45deg Active Border)", PALETTE["fg"]),
        ("Theme:", "Blakie [Dark Black / Cyber Cool]", PALETTE["cyan"]),
        ("Handle:", "github.com/idrisharis12", PALETTE["fg"]),
        ("Org:", "Anarchy Security Enterprise · Devselves", PALETTE["fg"]),
        ("Arsenal:", "Python · Go · GDScript · Bash · Nix", PALETTE["fg"]),
        ("Terminal:", "Alacritty / Foot / Ghostty", PALETTE["fg"]),
    ]
    row_parts = []
    ry = 152
    for key, val, val_color in rows:
        row_parts.append(
            f'    <text x="636" y="{ry}" class="mono" font-size="12.5" font-weight="700" fill="{PALETTE["cyan"]}">{escape(key)}</text>\n'
            f'    <text x="726" y="{ry}" class="mono" font-size="12.5" fill="{val_color}">{escape(val)}</text>'
        )
        ry += 24
    # Status row with pulsing green dot
    row_parts.append(
        f'    <text x="636" y="{ry}" class="mono" font-size="12.5" font-weight="700" fill="{PALETTE["cyan"]}">Status:</text>\n'
        f'    <circle cx="731" cy="{ry - 4}" r="4" fill="{PALETTE["green"]}" class="pulse-dot"/>\n'
        f'    <text x="743" y="{ry}" class="mono" font-size="12.5" font-weight="600" fill="{PALETTE["green"]}">Shipping tools, audits &amp; games</text>'
    )
    rows_svg = "\n".join(row_parts)

    extra_defs = f"""    <clipPath id="canvas-clip">
      <rect x="1" y="1" width="1198" height="398" rx="11"/>
    </clipPath>
    <clipPath id="win-title-clip">
      <rect x="65" y="53" width="1070" height="31" rx="9"/>
    </clipPath>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 400" width="100%" role="img" aria-label="Blakie Dark Cyber Omarchy OS Hero Banner">
{shared_defs(extra_defs)}
{shared_styles()}
  <!-- Outer Obsidian Canvas -->
  <rect x="1" y="1" width="1198" height="398" rx="12" fill="{PALETTE['dark_bg']}" stroke="{PALETTE['inactive']}" stroke-width="1.5"/>

  <g clip-path="url(#canvas-clip)">
    <!-- Horizon Glow + Perspective Cyber Grid -->
    <rect x="0" y="254" width="1200" height="40" fill="url(#horizon-fade)"/>
    <g>
{grid_svg}
    </g>

    <!-- Top Omarchy Bar -->
    <rect x="0" y="0" width="1200" height="32" fill="{PALETTE['bg']}"/>
    <line x1="0" y1="32" x2="1200" y2="32" stroke="{PALETTE['inactive']}" stroke-width="1"/>
{ws_svg}
    <text x="600" y="20" text-anchor="middle" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.5" fill="{PALETTE['fg_light']}">BLAKIE // OMARCHY OS — DARK CYBER</text>
    <circle cx="956" cy="16" r="3.5" fill="{PALETTE['green']}" class="pulse-dot"/>
    <text x="1182" y="20" text-anchor="end" class="mono" font-size="11" fill="{PALETTE['cyan']}">ONLINE · THEME: BLAKIE · UTC+8</text>
  </g>

  <!-- Centered Hyprland Terminal Window -->
  <rect x="64" y="52" width="1072" height="312" rx="10" fill="none" stroke="url(#hypr-border)" stroke-width="4" filter="url(#soft-glow)" class="glow-pulse"/>
  <rect x="64" y="52" width="1072" height="312" rx="10" fill="{PALETTE['bg']}" fill-opacity="0.96" stroke="url(#hypr-border)" stroke-width="2"/>

  <!-- Window Titlebar -->
  <g clip-path="url(#win-title-clip)">
    <rect x="65" y="53" width="1070" height="31" fill="{PALETTE['light_bg']}"/>
  </g>
  <line x1="65" y1="84" x2="1135" y2="84" stroke="{PALETTE['inactive']}" stroke-width="1"/>
  <circle cx="88" cy="68" r="5" fill="{PALETTE['red']}"/>
  <circle cx="106" cy="68" r="5" fill="{PALETTE['yellow']}"/>
  <circle cx="124" cy="68" r="5" fill="{PALETTE['green']}"/>
  <text x="600" y="72" text-anchor="middle" class="mono" font-size="12" fill="{PALETTE['fg_light']}">blakie@omarchy: ~ (blakie-dark-cyber)</text>

  <!-- Center Vertical Divider -->
  <line x1="606" y1="104" x2="606" y2="342" stroke="{PALETTE['inactive']}" stroke-width="1"/>

  <!-- Left Pane: Unlock-Style Cyber Emblem & Identity -->
  <g>
    <circle cx="104" cy="142" r="3" fill="{PALETTE['cyan']}" filter="url(#cyan-glow)"/>
    <path d="M 128 112 H 116 V 172 H 128" fill="none" stroke="{PALETTE['cyan']}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M 452 112 H 464 V 172 H 452" fill="none" stroke="{PALETTE['cyan']}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="476" cy="142" r="3" fill="{PALETTE['cyan']}" filter="url(#cyan-glow)"/>

    <text x="294" y="156" text-anchor="middle" class="mono" font-size="40" font-weight="800" letter-spacing="8" fill="{PALETTE['cyan']}" opacity="0.40" filter="url(#soft-glow)">BLAKIE</text>
    <text x="294" y="156" text-anchor="middle" class="mono" font-size="40" font-weight="800" letter-spacing="8" fill="url(#title-cyan)">BLAKIE</text>
    <text x="290" y="194" text-anchor="middle" class="mono" font-size="11.5" font-weight="600" letter-spacing="2.5" fill="{PALETTE['bright_cyan']}">// SECURE CORE SYSTEM //</text>

    <text x="96" y="226" class="sans" font-size="13.5" font-weight="700" fill="{PALETTE['fg']}">Security Researcher · CLI Systems · Godot 4 Game Dev</text>
    <text x="96" y="248" class="sans" font-size="12" fill="{PALETTE['fg_light']}">Building fast terminal tools, recon pipelines &amp; indie games</text>

{pills_svg}
{swatches_svg}
  </g>

  <!-- Right Pane: Fastfetch System Readout -->
  <g>
    <text x="636" y="118" class="mono" font-size="14" font-weight="700" fill="{PALETTE['cyan']}">blakie@omarchy</text>
    <line x1="636" y1="126" x2="848" y2="126" stroke="{PALETTE['cyan']}" stroke-width="1.5" stroke-opacity="0.8"/>
{rows_svg}
  </g>
</svg>
"""


def build_divider() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 20" width="100%" role="img" aria-hidden="true">
  <defs>
    <linearGradient id="div-line" x1="0%" y1="50%" x2="100%" y2="50%">
      <stop offset="0%" stop-color="{PALETTE['dark_bg']}" stop-opacity="0"/>
      <stop offset="25%" stop-color="{PALETTE['border_blue']}" stop-opacity="0.7"/>
      <stop offset="50%" stop-color="{PALETTE['cyan']}" stop-opacity="1"/>
      <stop offset="75%" stop-color="{PALETTE['border_blue']}" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="{PALETTE['dark_bg']}" stop-opacity="0"/>
    </linearGradient>
    <filter id="div-glow" x="-10%" y="-200%" width="120%" height="500%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>
  <rect x="40" y="9" width="1120" height="2" fill="url(#div-line)" filter="url(#div-glow)"/>
  <polygon points="600,4 606,10 600,16 594,10" fill="{PALETTE['cyan']}" filter="url(#div-glow)"/>
</svg>
"""


def build_project_card(
    slug: str,
    lang: str,
    accent: str,
    line1: str,
    line2: str,
    tags: list[str],
) -> str:
    lang_w = round(len(lang) * 7.8 + 24)
    lang_x = 566 - lang_w

    tag_parts = []
    tx = 24
    for tag in tags:
        tw = round(len(tag) * 7.2 + 22)
        tag_parts.append(
            f'  <rect x="{tx}" y="128" width="{tw}" height="24" rx="6" fill="{PALETTE["selection"]}" stroke="{PALETTE["muted"]}" stroke-width="1"/>\n'
            f'  <text x="{tx + tw / 2:.1f}" y="144" text-anchor="middle" class="mono" font-size="11" fill="{PALETTE["fg_light"]}">{escape(tag)}</text>'
        )
        tx += tw + 8
    tags_svg = "\n".join(tag_parts)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 590 176" width="100%" role="img" aria-label="{escape(slug)} project card">
  <defs>
    <linearGradient id="card-accent-{escape(slug)}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{PALETTE['border_blue']}" stop-opacity="0.45"/>
    </linearGradient>
    <clipPath id="card-clip-{escape(slug)}">
      <rect x="2" y="2" width="586" height="172" rx="10"/>
    </clipPath>
  </defs>
{shared_styles()}
  <!-- Card Surface -->
  <rect x="2" y="2" width="586" height="172" rx="10" fill="{PALETTE['bg']}" stroke="{PALETTE['inactive']}" stroke-width="1.5"/>
  <g clip-path="url(#card-clip-{escape(slug)})">
    <rect x="2" y="2" width="586" height="4" fill="url(#card-accent-{escape(slug)})"/>
  </g>

  <!-- Header -->
  <circle cx="29" cy="34" r="5" fill="{accent}"/>
  <text x="44" y="39" class="mono" font-size="16" font-weight="700" fill="{PALETTE['fg_bright']}">{escape(slug)}</text>

  <!-- Language Pill -->
  <rect x="{lang_x}" y="22" width="{lang_w}" height="24" rx="12" fill="{PALETTE['selection']}" stroke="{accent}" stroke-opacity="0.75" stroke-width="1"/>
  <text x="{lang_x + lang_w / 2:.1f}" y="38" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="{accent}">{escape(lang)}</text>

  <!-- Description -->
  <text x="24" y="74" class="sans" font-size="13.5" fill="{PALETTE['fg']}">{escape(line1)}</text>
  <text x="24" y="95" class="sans" font-size="13.5" fill="{PALETTE['fg_light']}">{escape(line2)}</text>

  <!-- Footer Tags & Action -->
{tags_svg}
  <text x="566" y="144" text-anchor="end" class="mono" font-size="11.5" font-weight="600" fill="{accent}">↗ view repo</text>
</svg>
"""


def build_stack_matrix() -> str:
    categories = [
        ("LANGUAGES", PALETTE["cyan"], ["Python", "Go", "GDScript", "Bash / Zsh", "SQL", "JavaScript", "Nix"]),
        ("SECURITY", PALETTE["red"], ["Web Recon", "OSINT & Pipelines", "OWASP ZAP", "Wazuh", "BLE / Reverse Eng", "CTFd"]),
        ("SYSTEMS", PALETTE["green"], ["Omarchy Linux", "Arch Linux", "Hyprland", "Wayland", "Kitty / Sixel", "Docker", "GitHub Actions"]),
        ("GAME & AI", PALETTE["magenta"], ["Godot 4", "Shaders & Pixel Art", "Bubbletea TUI", "FastAPI", "LLM Tooling"]),
    ]

    rows_svg = []
    ry = 60
    for cat_name, accent, items in categories:
        rows_svg.append(
            f'  <text x="26" y="{ry + 18}" class="mono" font-size="11.5" font-weight="700" letter-spacing="1.2" fill="{accent}">{escape(cat_name)}</text>'
        )
        px = 152
        for item in items:
            pw = round(len(item) * 7.8 + 30)
            rows_svg.append(
                f'  <rect x="{px}" y="{ry}" width="{pw}" height="26" rx="6" fill="{PALETTE["selection"]}" stroke="{accent}" stroke-opacity="0.55" stroke-width="1"/>\n'
                f'  <text x="{px + pw / 2:.1f}" y="{ry + 17}" text-anchor="middle" class="mono" font-size="11.5" font-weight="600" fill="{PALETTE["fg"]}">{escape(item)}</text>'
            )
            px += pw + 10
        ry += 42

    body = "\n".join(rows_svg)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 236" width="100%" role="img" aria-label="Blakie Tech Arsenal Matrix">
{shared_defs('  <clipPath id="stack-clip"><rect x="2" y="2" width="1196" height="32" rx="9"/></clipPath>')}
{shared_styles()}
  <rect x="2" y="2" width="1196" height="232" rx="10" fill="{PALETTE['bg']}" stroke="url(#hypr-border)" stroke-width="2"/>
  <g clip-path="url(#stack-clip)">
    <rect x="2" y="2" width="1196" height="32" fill="{PALETTE['light_bg']}"/>
  </g>
  <line x1="2" y1="34" x2="1198" y2="34" stroke="{PALETTE['inactive']}" stroke-width="1"/>
  <circle cx="24" cy="18" r="5" fill="{PALETTE['red']}"/>
  <circle cx="42" cy="18" r="5" fill="{PALETTE['yellow']}"/>
  <circle cx="60" cy="18" r="5" fill="{PALETTE['green']}"/>
  <text x="600" y="22" text-anchor="middle" class="mono" font-size="12" fill="{PALETTE['fg_light']}">blakie@omarchy: ~/arsenal — tech stack</text>
{body}
</svg>
"""


def build_theme_palette() -> str:
    swatches = [
        ("background", PALETTE["bg"], PALETTE["fg_dark"]),
        ("selection", PALETTE["selection"], PALETTE["muted"]),
        ("cyan", PALETTE["cyan"], PALETTE["cyan"]),
        ("border_blue", PALETTE["border_blue"], PALETTE["border_blue"]),
        ("blue", PALETTE["blue"], PALETTE["blue"]),
        ("green", PALETTE["green"], PALETTE["green"]),
        ("yellow", PALETTE["yellow"], PALETTE["yellow"]),
        ("orange", PALETTE["orange"], PALETTE["orange"]),
        ("red", PALETTE["red"], PALETTE["red"]),
        ("magenta", PALETTE["magenta"], PALETTE["magenta"]),
    ]

    cards = []
    start_x = 24
    card_w = 106
    gap = 10
    for idx, (name, hex_c, border_c) in enumerate(swatches):
        cx = start_x + idx * (card_w + gap)
        cards.append(
            f'  <rect x="{cx}" y="48" width="{card_w}" height="64" rx="7" fill="{PALETTE["dark_bg"]}" stroke="{PALETTE["inactive"]}" stroke-width="1"/>\n'
            f'  <rect x="{cx + 8}" y="56" width="{card_w - 16}" height="22" rx="4" fill="{hex_c}" stroke="{border_c}" stroke-opacity="0.8" stroke-width="1"/>\n'
            f'  <text x="{cx + card_w / 2:.1f}" y="93" text-anchor="middle" class="mono" font-size="10.5" font-weight="700" fill="{PALETTE["fg"]}">{escape(name)}</text>\n'
            f'  <text x="{cx + card_w / 2:.1f}" y="106" text-anchor="middle" class="mono" font-size="10" fill="{PALETTE["fg_light"]}">{escape(hex_c)}</text>'
        )
    cards_svg = "\n".join(cards)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 128" width="100%" role="img" aria-label="Blakie Omarchy Theme Palette">
{shared_defs('  <clipPath id="pal-clip"><rect x="2" y="2" width="1196" height="32" rx="9"/></clipPath>')}
{shared_styles()}
  <rect x="2" y="2" width="1196" height="124" rx="10" fill="{PALETTE['bg']}" stroke="url(#hypr-border)" stroke-width="2"/>
  <g clip-path="url(#pal-clip)">
    <rect x="2" y="2" width="1196" height="32" fill="{PALETTE['light_bg']}"/>
  </g>
  <line x1="2" y1="34" x2="1198" y2="34" stroke="{PALETTE['inactive']}" stroke-width="1"/>
  <circle cx="24" cy="18" r="5" fill="{PALETTE['red']}"/>
  <circle cx="42" cy="18" r="5" fill="{PALETTE['yellow']}"/>
  <circle cx="60" cy="18" r="5" fill="{PALETTE['green']}"/>
  <text x="600" y="22" text-anchor="middle" class="mono" font-size="12" fill="{PALETTE['fg_light']}">~/.config/omarchy/themes/blakie/colors.toml</text>
{cards_svg}
</svg>
"""


def build_footer() -> str:
    grid = []
    for y in (40, 56, 74):
        grid.append(
            f'    <line x1="0" y1="{y}" x2="1200" y2="{y}" stroke="{PALETTE["cyan"]}" stroke-opacity="0.14" stroke-width="1"/>'
        )
    for x in range(0, 1201, 80):
        grid.append(
            f'    <line x1="{x}" y1="40" x2="{600 + (x - 600) * 1.35:.1f}" y2="96" stroke="{PALETTE["cyan"]}" stroke-opacity="0.14" stroke-width="1"/>'
        )
    grid_svg = "\n".join(grid)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 96" width="100%" role="img" aria-label="Blakie Dark Cyber Footer">
{shared_defs('  <clipPath id="foot-clip"><rect x="2" y="2" width="1196" height="92" rx="10"/></clipPath>')}
{shared_styles()}
  <rect x="2" y="2" width="1196" height="92" rx="10" fill="{PALETTE['dark_bg']}" stroke="{PALETTE['inactive']}" stroke-width="1.5"/>
  <g clip-path="url(#foot-clip)">
{grid_svg}
  </g>
  <text x="600" y="44" text-anchor="middle" class="mono" font-size="14" font-weight="700" letter-spacing="3" fill="{PALETTE['cyan']}" filter="url(#cyan-glow)">· [ B L A K I E ] ·</text>
  <text x="600" y="68" text-anchor="middle" class="mono" font-size="11.5" letter-spacing="2" fill="{PALETTE['fg_light']}">OMARCHY LINUX  ·  HYPRLAND  ·  DARK CYBER</text>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, str] = {
        "hero-banner.svg": build_hero_banner(),
        "divider.svg": build_divider(),
        "card-ani-sync.svg": build_project_card(
            slug="ani-sync",
            lang="Python",
            accent=PALETTE["cyan"],
            line1="Zero-buffering terminal anime streamer & downloader",
            line2="64x turbo engine, RAM caching, AniSkip & MAL/AniList sync",
            tags=["CLI", "MPV", "AniSkip", "Cross-Platform"],
        ),
        "card-read-sync.svg": build_project_card(
            slug="read-sync",
            lang="Python",
            accent=PALETTE["green"],
            line1="High-performance terminal manga & webtoon reader",
            line2="64x prefetch, Kitty/Sixel GPU rendering & OPDS server",
            tags=["Terminal", "Kitty/Sixel", "QuickJS", "OPDS"],
        ),
        "card-tanya.svg": build_project_card(
            slug="Tanya",
            lang="Go",
            accent=PALETTE["red"],
            line1="Single-binary 17-module automated web recon pipeline",
            line2="Full-screen Bubbletea TUI for authorized security testing",
            tags=["AppSec", "Bubbletea", "Recon", "Single-Binary"],
        ),
        "card-warung-kalut.svg": build_project_card(
            slug="WarungKalut",
            lang="GDScript",
            accent=PALETTE["yellow"],
            line1="Chaotic Malaysian street-food co-op cooking game",
            line2="Built in Godot 4 with authentic dishes for Xsolla Jam",
            tags=["Godot 4", "Co-op", "Game Jam", "Malaysian"],
        ),
        "card-anti-kepam.svg": build_project_card(
            slug="Anti-Kepam",
            lang="GDScript",
            accent=PALETTE["magenta"],
            line1="Cel-shaded Vice-City-style Godot 4 comedy adventure",
            line2="Bilingual English & Malay hub exploration & mini-games",
            tags=["Godot 4", "Cel-Shaded", "Bilingual", "Indie Game"],
        ),
        "card-umdac.svg": build_project_card(
            slug="umdac-datathom-2026",
            lang="Analytics",
            accent=PALETTE["blue"],
            line1="Reverse-engineering SWIFT cross-border payment dynamics",
            line2="Causal rules & graph anomaly profiles for UMDAC Datathon",
            tags=["Data Science", "SWIFT", "Graph", "UMDAC 2026"],
        ),
        "stack-matrix.svg": build_stack_matrix(),
        "theme-palette.svg": build_theme_palette(),
        "footer.svg": build_footer(),
    }

    for filename, content in outputs.items():
        path = ASSETS / filename
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path.relative_to(ROOT)} ({len(content)} bytes)")


if __name__ == "__main__":
    main()
