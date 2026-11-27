#!/usr/bin/env python3
"""Fetch live public GitHub telemetry for idrisharis12 and render assets/telemetry.svg."""

from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "assets" / "telemetry.svg"
USERNAME = "idrisharis12"

PALETTE = {
    "bg": "#08080a",
    "dark_bg": "#040405",
    "light_bg": "#101216",
    "selection": "#141e2e",
    "muted": "#232d3f",
    "inactive": "#182234",
    "fg": "#e6edf3",
    "fg_light": "#94a3b8",
    "fg_dark": "#5c6b7e",
    "fg_bright": "#ffffff",
    "cyan": "#00f0ff",
    "blue": "#38bdf8",
    "border_blue": "#0077ff",
    "green": "#00f59b",
    "yellow": "#ffd13b",
    "red": "#ff3864",
    "magenta": "#a855f7",
}

MONO_FONT = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', monospace"
SANS_FONT = "ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    organizations(first: 10) {
      totalCount
      nodes { login }
    }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
            }
          }
        }
      }
    }
  }
}
"""


def fetch_github_telemetry(token: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "blakie-profile-telemetry",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")
    return data["data"]["user"]


def render_telemetry_svg(user: dict) -> str:
    contrib = user["contributionsCollection"]
    cal = contrib["contributionCalendar"]
    total_contribs = int(cal["totalContributions"])
    total_commits = int(contrib["totalCommitContributions"])

    repos_data = user["repositories"]
    public_repos = int(repos_data["totalCount"])
    nodes = repos_data["nodes"]
    total_stars = sum(int(r["stargazerCount"]) for r in nodes)
    total_forks = sum(int(r["forkCount"]) for r in nodes)
    followers = int(user["followers"]["totalCount"])
    org_count = int(user["organizations"]["totalCount"])

    # Last 16 weeks weekly contribution sums
    weeks = cal["weeks"][-16:]
    weekly_totals = [sum(int(d["contributionCount"]) for d in w["contributionDays"]) for w in weeks]
    max_week = max(weekly_totals) if weekly_totals else 1
    if max_week == 0:
        max_week = 1

    # Aggregate public language byte sizes
    lang_sizes: dict[str, int] = {}
    for repo in nodes:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_sizes[name] = lang_sizes.get(name, 0) + int(edge["size"])

    total_bytes = sum(lang_sizes.values()) or 1
    top_langs = sorted(lang_sizes.items(), key=lambda kv: -kv[1])[:6]

    # Metric boxes (2 columns x 3 rows inside left 590x316 tile)
    metrics = [
        ("CONTRIBUTIONS (1Y)", str(total_contribs), PALETTE["cyan"]),
        ("COMMITS (1Y)", str(total_commits), PALETTE["green"]),
        ("PUBLIC REPOS", str(public_repos), PALETTE["blue"]),
        ("STARS / FORKS", f"{total_stars} / {total_forks}", PALETTE["yellow"]),
        ("FOLLOWERS", str(followers), PALETTE["magenta"]),
        ("ORGANIZATIONS", str(org_count), PALETTE["red"]),
    ]

    metric_svg = []
    for idx, (label, value, color) in enumerate(metrics):
        col = idx % 2
        row = idx // 2
        bx = 22 + col * 276
        by = 50 + row * 56
        metric_svg.append(
            f'  <rect x="{bx}" y="{by}" width="266" height="46" rx="7" fill="{PALETTE["dark_bg"]}" stroke="{PALETTE["inactive"]}" stroke-width="1"/>\n'
            f'  <rect x="{bx}" y="{by + 8}" width="3" height="30" rx="1.5" fill="{color}"/>\n'
            f'  <text x="{bx + 14}" y="{by + 19}" class="mono" font-size="10" font-weight="600" letter-spacing="0.8" fill="{PALETTE["fg_light"]}">{escape(label)}</text>\n'
            f'  <text x="{bx + 14}" y="{by + 38}" class="mono" font-size="16" font-weight="700" fill="{color}">{escape(value)}</text>'
        )

    # 16-week activity bar chart inside left tile bottom (y=226..298)
    bars_svg = []
    chart_x = 22
    chart_base_y = 294
    max_bar_h = 42
    bar_w = 24
    bar_gap = 10
    for i, val in enumerate(weekly_totals):
        bx = chart_x + i * (bar_w + bar_gap)
        bh = 4 if val == 0 else max(6, round((val / max_week) * max_bar_h))
        by = chart_base_y - bh
        if val == 0:
            fill_c = PALETTE["inactive"]
            op = "0.8"
        elif val >= max_week * 0.65:
            fill_c = PALETTE["green"]
            op = "0.95"
        elif val >= max_week * 0.30:
            fill_c = PALETTE["cyan"]
            op = "0.9"
        else:
            fill_c = PALETTE["blue"]
            op = "0.75"
        bars_svg.append(
            f'  <rect x="{bx}" y="{by}" width="{bar_w}" height="{bh}" rx="3" fill="{fill_c}" fill-opacity="{op}"/>'
        )

    # Top 6 language bars inside right tile (x=610..1200)
    lang_colors = [
        PALETTE["cyan"],
        PALETTE["green"],
        PALETTE["blue"],
        PALETTE["yellow"],
        PALETTE["magenta"],
        PALETTE["red"],
    ]
    lang_svg = []
    ly = 56
    bar_max_w = 542
    for idx, (lang_name, size) in enumerate(top_langs):
        pct = (size / total_bytes) * 100.0
        fill_w = max(8, round((pct / 100.0) * bar_max_w))
        color = lang_colors[idx % len(lang_colors)]
        lang_svg.append(
            f'  <text x="634" y="{ly}" class="mono" font-size="12" font-weight="700" fill="{PALETTE["fg"]}">{escape(lang_name)}</text>\n'
            f'  <text x="1176" y="{ly}" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="{color}">{pct:.1f}%</text>\n'
            f'  <rect x="634" y="{ly + 8}" width="{bar_max_w}" height="10" rx="5" fill="{PALETTE["selection"]}"/>\n'
            f'  <rect x="634" y="{ly + 8}" width="{fill_w}" height="10" rx="5" fill="{color}"/>'
        )
        ly += 38

    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 324" width="100%" role="img" aria-label="Blakie Live GitHub Telemetry">
  <defs>
    <linearGradient id="hypr-border" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{PALETTE['cyan']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{PALETTE['border_blue']}" stop-opacity="0.95"/>
    </linearGradient>
    <clipPath id="left-title-clip">
      <rect x="2" y="2" width="586" height="32" rx="9"/>
    </clipPath>
    <clipPath id="right-title-clip">
      <rect x="612" y="2" width="586" height="32" rx="9"/>
    </clipPath>
  </defs>
  <style>
    .mono {{ font-family: {MONO_FONT}; }}
    .sans {{ font-family: {SANS_FONT}; }}
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    .pulse-dot {{ animation: pulseDot 2.4s ease-in-out infinite; }}
  </style>

  <!-- Left Tile: GitHub Telemetry -->
  <rect x="2" y="2" width="586" height="318" rx="10" fill="{PALETTE['bg']}" stroke="url(#hypr-border)" stroke-width="2"/>
  <g clip-path="url(#left-title-clip)">
    <rect x="2" y="2" width="586" height="32" fill="{PALETTE['light_bg']}"/>
  </g>
  <line x1="2" y1="34" x2="588" y2="34" stroke="{PALETTE['inactive']}" stroke-width="1"/>
  <circle cx="24" cy="18" r="5" fill="{PALETTE['red']}"/>
  <circle cx="42" cy="18" r="5" fill="{PALETTE['yellow']}"/>
  <circle cx="60" cy="18" r="5" fill="{PALETTE['green']}"/>
  <text x="295" y="22" text-anchor="middle" class="mono" font-size="12" fill="{PALETTE['fg_light']}">sys://github-telemetry — {USERNAME}</text>

{chr(10).join(metric_svg)}

  <text x="22" y="236" class="mono" font-size="10.5" font-weight="700" letter-spacing="1" fill="{PALETTE['fg_light']}">16-WEEK CONTRIBUTION CADENCE</text>
  <text x="566" y="236" text-anchor="end" class="mono" font-size="10.5" fill="{PALETTE['cyan']}">peak: {max_week}/wk</text>
  <rect x="22" y="294" width="544" height="1" fill="{PALETTE['inactive']}"/>
{chr(10).join(bars_svg)}

  <!-- Right Tile: Language Matrix -->
  <rect x="612" y="2" width="586" height="318" rx="10" fill="{PALETTE['bg']}" stroke="url(#hypr-border)" stroke-width="2"/>
  <g clip-path="url(#right-title-clip)">
    <rect x="612" y="2" width="586" height="32" fill="{PALETTE['light_bg']}"/>
  </g>
  <line x1="612" y1="34" x2="1198" y2="34" stroke="{PALETTE['inactive']}" stroke-width="1"/>
  <circle cx="634" cy="18" r="5" fill="{PALETTE['red']}"/>
  <circle cx="652" cy="18" r="5" fill="{PALETTE['yellow']}"/>
  <circle cx="670" cy="18" r="5" fill="{PALETTE['green']}"/>
  <text x="905" y="22" text-anchor="middle" class="mono" font-size="12" fill="{PALETTE['fg_light']}">sys://language-matrix — public repos</text>

{chr(10).join(lang_svg)}

  <circle cx="639" cy="297" r="3.5" fill="{PALETTE['green']}" class="pulse-dot"/>
  <text x="650" y="301" class="mono" font-size="10.5" fill="{PALETTE['fg_light']}">Live GraphQL sync · Public owner repos only</text>
  <text x="1176" y="301" text-anchor="end" class="mono" font-size="10.5" fill="{PALETTE['fg_dark']}">Updated {escape(now_str)}</text>
</svg>
"""


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        raise SystemExit("GITHUB_TOKEN environment variable is required.")
    user = fetch_github_telemetry(token)
    svg = render_telemetry_svg(user)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Wrote {OUT_PATH.relative_to(ROOT)} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
