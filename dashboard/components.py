from html import escape
from itertools import count
import re

import pandas as pd

import streamlit as st

from dashboard.data import (
    DASHBOARD_DATASETS,
    METRIC_LABELS,
    dataset_label,
    load_dataset,
    metric_options,
)


STAT_COLORS = {
    "Runs": "#ff9933",
    "Bat Avg": "#55aaff",
    "100s": "#138808",
    "Mat": "#67b7ff",
    "Wkts": "#2fb344",
    "Bowl Avg": "#ffad5c",
    "Ct": "#ffb56b",
    "5w": "#ffd166",
}
STAT_ICONS = {
    "Runs": "🏏",
    "Bat Avg": "📈",
    "100s": "💯",
    "Mat": "🎟️",
    "Wkts": "🎯",
    "Bowl Avg": "🔴",
    "Ct": "🙌",
    "5w": "⭐",
}
TEAM_MARKS = {
    "Australia": "🇦🇺",
    "Bangladesh": "🇧🇩",
    "Bermuda": "🇧🇲",
    "England": "🇬🇧",
    "Ireland": "🇮🇪",
    "Kenya": "🇰🇪",
    "Namibia": "🇳🇦",
    "Netherlands": "🇳🇱",
    "New Zealand": "🇳🇿",
    "Pakistan": "🇵🇰",
    "South Africa": "🇿🇦",
    "Sri Lanka": "🇱🇰",
    "U.A.E.": "🇦🇪",
    "West Indies": "🏏",
    "Zimbabwe": "🇿🇼",
}
TABLE_IDS = count()


def apply_dashboard_theme() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
        :root { --ink: #f7fbff; --muted: #afc3dc; --saffron: #ff9933; --india-green: #138808; --india-blue: #1e5aaa; }
        .stApp { background: radial-gradient(ellipse at 4% 0%, rgba(30, 90, 170, .38) 0%, transparent 36%), radial-gradient(ellipse at 95% 16%, rgba(19, 136, 8, .16) 0%, transparent 38%), #071426; color: var(--ink); }
        [data-testid="stHeader"] { background: transparent; }
        .block-container { max-width: 1220px; padding-top: 2.4rem; padding-bottom: 3rem; }
        html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
        h1, h2, h3 { font-family: 'Manrope', sans-serif; letter-spacing: -0.035em; }
        .stApp::before { content: ''; position: fixed; z-index: 999; top: 0; left: 0; right: 0; height: 4px; background: linear-gradient(90deg, #ff9933 0 33.333%, #fff 33.333% 66.666%, #138808 66.666% 100%); }
        .eyebrow { color: #ffb36b; font-size: .73rem; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; }
        .hero-title { background: linear-gradient(95deg, #ff9933 0%, #fff 38%, #62a8ff 68%, #138808 100%); background-clip: text; -webkit-background-clip: text; color: transparent; font-family: 'Manrope', sans-serif; font-size: clamp(2.4rem, 5vw, 4.2rem); font-weight: 800; letter-spacing: -.065em; line-height: 1.03; margin: .55rem 0 .85rem; }
        .hero-copy { color: var(--muted); font-size: 1rem; max-width: 680px; line-height: 1.7; margin-bottom: 1.8rem; }
        .quote-marquee { overflow: hidden; margin: 0 0 1.8rem; border: 1px solid rgba(85, 170, 255, .32); border-radius: 14px; background: linear-gradient(100deg, rgba(255, 153, 51, .12), rgba(30, 90, 170, .42) 55%, rgba(19, 136, 8, .12)); box-shadow: 0 10px 28px rgba(0, 0, 0, .16); }
        .quote-marquee-track { display: flex; width: max-content; animation: quote-marquee-scroll 78s linear infinite; }
        .quote-marquee:hover .quote-marquee-track { animation-play-state: paused; }
        .quote-marquee-group { display: flex; flex: 0 0 auto; align-items: center; gap: 2.5rem; padding: 1rem 1.25rem; }
        .quote-marquee-item { display: inline-flex; align-items: center; gap: .65rem; color: #edf7ff; font-size: .88rem; white-space: nowrap; }
        .quote-marquee-mark { color: #ff9933; font-family: Georgia, serif; font-size: 1.7rem; line-height: .7; }
        @keyframes quote-marquee-scroll { to { transform: translateX(-50%); } }
        @media (prefers-reduced-motion: reduce) { .quote-marquee { overflow-x: auto; } .quote-marquee-track { animation: none; } }
        [data-testid="stMetric"] { background: linear-gradient(145deg, rgba(30, 90, 170, .48), rgba(10, 38, 72, .76)); border: 1px solid rgba(85, 170, 255, .32); border-radius: 16px; padding: 1rem 1.1rem; box-shadow: 0 12px 30px rgba(0, 0, 0, .15); }
        [data-testid="stMetricLabel"] { color: #c2cce2; font-size: .82rem; }
        [data-testid="stMetricValue"] { color: #fff; font-family: 'Manrope', sans-serif; font-size: 1.85rem; font-weight: 700; }
        [data-testid="stMetricDelta"] { color: #91efbd; }
        [data-testid="stSelectbox"] label { color: #d3daf0; }
        [data-testid="stBaseButton-primary"] { background: linear-gradient(135deg, #1e5aaa, #174b84); border: 1px solid rgba(101, 183, 255, .55); color: #fff; }
        [data-testid="stBaseButton-primary"]:hover { background: linear-gradient(135deg, #2e78c9, #1b6b43); border-color: #85c7ff; color: #fff; }
        [data-testid="stBaseButton-secondary"] { background: #102a4a; border: 1px solid rgba(85, 170, 255, .32); color: #edf7ff; }
        [data-testid="stBaseButton-secondary"]:hover { background: #164a79; border-color: #55aaff; color: #fff; }
        .st-key-context-dataset-grid [data-testid="stBaseButton-secondary"],
        .st-key-situations-dataset-grid [data-testid="stBaseButton-secondary"],
        .st-key-explorer-dataset-grid [data-testid="stBaseButton-secondary"] {
            min-height: 3.75rem;
            justify-content: space-between;
            padding: .8rem 1rem;
            border-radius: 13px;
            text-align: left;
            line-height: 1.35;
            transition: background .2s ease, border-color .2s ease, box-shadow .2s ease, transform .2s ease;
        }
        .st-key-context-dataset-grid [data-testid="stBaseButton-secondary"]::after,
        .st-key-situations-dataset-grid [data-testid="stBaseButton-secondary"]::after,
        .st-key-explorer-dataset-grid [data-testid="stBaseButton-secondary"]::after {
            content: '↗';
            flex: 0 0 auto;
            margin-left: .75rem;
            color: #ffb36b;
            font-size: 1rem;
            transition: transform .2s ease;
        }
        .st-key-context-dataset-grid [data-testid="stBaseButton-secondary"]:hover,
        .st-key-situations-dataset-grid [data-testid="stBaseButton-secondary"]:hover,
        .st-key-explorer-dataset-grid [data-testid="stBaseButton-secondary"]:hover {
            border-color: rgba(255, 179, 107, .72);
            box-shadow: 0 8px 20px rgba(0, 0, 0, .2);
            transform: translateY(-2px);
        }
        .st-key-context-dataset-grid [data-testid="stBaseButton-secondary"]:hover::after,
        .st-key-situations-dataset-grid [data-testid="stBaseButton-secondary"]:hover::after,
        .st-key-explorer-dataset-grid [data-testid="stBaseButton-secondary"]:hover::after { transform: translate(2px, -2px); }
        .st-key-context-dataset-grid [data-testid="stBaseButton-secondary"]:focus-visible,
        .st-key-situations-dataset-grid [data-testid="stBaseButton-secondary"]:focus-visible,
        .st-key-explorer-dataset-grid [data-testid="stBaseButton-secondary"]:focus-visible { outline: 2px solid #ffbd76; outline-offset: 3px; }
        [class*="st-key-opposition-ranking-"] [data-testid="stBaseButton-secondary"] { min-height: 0; padding: 0; border: 0; background: transparent; box-shadow: none; color: #82bdff; font-size: .78rem; font-weight: 600; text-decoration: none; }
        [class*="st-key-opposition-ranking-"] [data-testid="stBaseButton-secondary"]:hover { border: 0; background: transparent; color: #ffb36b; text-decoration: none; }
        [class*="st-key-opposition-ranking-"] [data-testid="stBaseButton-secondary"]:focus-visible { outline: 2px solid #ffbd76; outline-offset: 3px; }
        .st-key-year-selector [data-testid="stBaseButton-secondary"] { min-height: 2.65rem; border-radius: 999px; background: linear-gradient(145deg, rgba(30, 90, 170, .58), rgba(16, 42, 74, .94)); border-color: rgba(116, 186, 255, .42); box-shadow: 0 5px 14px rgba(0, 0, 0, .16); font-family: 'Manrope', sans-serif; font-weight: 700; font-variant-numeric: tabular-nums; transition: background .2s ease, border-color .2s ease, box-shadow .2s ease, transform .2s ease; }
        .st-key-year-selector [data-testid="stBaseButton-secondary"]:hover { background: linear-gradient(135deg, #ff9933, #e87b1c); border-color: #ffc078; box-shadow: 0 7px 18px rgba(255, 153, 51, .22); color: #101b2c; transform: translateY(-2px); }
        .st-key-year-selector [data-testid="stBaseButton-secondary"]:focus-visible { outline: 2px solid #ffbd76; outline-offset: 3px; }
        [data-testid="stDialog"] {
            border: 1px solid rgba(101, 183, 255, .46);
            border-radius: 20px;
            background:
                radial-gradient(ellipse at 100% 0%, rgba(19, 136, 8, .2), transparent 38%),
                radial-gradient(ellipse at 0% 100%, rgba(255, 153, 51, .16), transparent 42%),
                linear-gradient(145deg, #102947, #0d1c31 70%, #11233a);
            box-shadow: 0 24px 70px rgba(0, 0, 0, .48), 0 0 0 1px rgba(255, 255, 255, .035);
            color: #f7fbff;
            animation: profile-modal-enter .24s cubic-bezier(.2, .8, .2, 1);
        }
        [data-testid="stDialog"]::backdrop { background: rgba(4, 17, 34, .72); backdrop-filter: blur(5px); }
        [data-testid="stDialog"] > div { background: transparent; }
        @keyframes profile-modal-enter { from { opacity: 0; transform: translateY(10px) scale(.985); } to { opacity: 1; transform: translateY(0) scale(1); } }
        .stat-card-controls { display: flex; justify-content: flex-end; gap: 8px; padding: 1px 3px 7px; }
        .stat-arrow { display: inline-flex; align-items: center; justify-content: center; width: 36px; height: 32px; padding: 0; border: 1px solid #315d91; border-radius: 9px; background: linear-gradient(145deg, #1e5aaa, #102a4a); color: #fff; cursor: pointer; font-size: 1.05rem; transition: background .2s ease, transform .2s ease, opacity .2s ease; }
        .stat-arrow:hover:not(:disabled) { background: linear-gradient(145deg, #2e78c9, #1b6b43); transform: translateY(-1px); }
        .stat-arrow:disabled { cursor: default; opacity: .35; }
        .stat-card-viewport { display: flex; gap: 14px; overflow-x: auto; overscroll-behavior-x: contain; padding: 5px 3px 14px; scroll-behavior: smooth; scroll-snap-type: x proximity; -webkit-overflow-scrolling: touch; scrollbar-width: none; }
        .stat-card-viewport::-webkit-scrollbar { display: none; }
        .stat-card { --card-accent: #55aaff; position: relative; flex: 0 0 276px; min-height: 225px; padding: 17px; overflow: hidden; scroll-snap-align: start; border: 1px solid color-mix(in srgb, var(--card-accent) 42%, #213653); border-radius: 17px; background: linear-gradient(145deg, color-mix(in srgb, var(--card-accent) 18%, #12253d), #0d1a2d 82%); box-shadow: 0 12px 28px rgba(0, 0, 0, .2); }
        .stat-card::before { content: ''; position: absolute; width: 130px; height: 130px; border-radius: 50%; right: -48px; top: -66px; background: color-mix(in srgb, var(--card-accent) 25%, transparent); filter: blur(2px); }
        .stat-card-heading { position: relative; display: flex; align-items: center; gap: 9px; color: #d9deef; font-size: .79rem; font-weight: 700; letter-spacing: .07em; text-transform: uppercase; }
        .stat-card-icon { display: inline-flex; align-items: center; justify-content: center; width: 30px; height: 30px; border-radius: 9px; background: color-mix(in srgb, var(--card-accent) 22%, #20233a); font-size: 1rem; }
        .stat-card-highlight { position: relative; display: flex; flex-direction: column; gap: 2px; margin: 15px 0 12px; }
        .stat-card-highlight strong { color: #fff; font-family: 'Manrope', sans-serif; font-size: 1.7rem; letter-spacing: -.04em; }
        .stat-card-highlight span { color: var(--card-accent); font-size: .8rem; font-weight: 600; }
        .stat-card-bars { position: relative; display: grid; gap: 8px; }
        .stat-bar-row { display: grid; grid-template-columns: minmax(0, 1fr) 92px 42px; align-items: center; gap: 7px; color: #bac4dc; font-size: .69rem; }
        .stat-bar-label { display: flex; align-items: center; gap: 5px; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
        .team-mark { display: inline-flex; justify-content: center; align-items: center; flex: 0 0 21px; width: 21px; height: 21px; border: 1px solid rgba(255,255,255,.16); border-radius: 50%; background: #163454; font-size: .85rem; }
        .stat-bar-track { height: 6px; overflow: hidden; border-radius: 999px; background: #1d3552; }
        .stat-bar-fill { display: block; height: 100%; border-radius: inherit; }
        .stat-bar-value { color: #f3f5ff; font-variant-numeric: tabular-nums; text-align: right; }
        .stat-sparkline { display: block; width: 100%; height: 82px; margin-top: 7px; overflow: visible; }
        .stat-card-foot { display: flex; justify-content: space-between; margin-top: 3px; color: #8f9ab6; font-size: .68rem; }
        .batting-order-chart { display: grid; grid-template-columns: 220px minmax(280px, 520px); align-items: center; gap: 24px; min-height: 245px; margin: 6px 0 12px; padding: 18px 24px; border: 1px solid rgba(85, 170, 255, .28); border-radius: 18px; background: linear-gradient(145deg, rgba(30, 90, 170, .22), rgba(10, 38, 72, .58)); box-shadow: 0 12px 30px rgba(0, 0, 0, .16); }
        .batting-order-donut { --batting-share: 180deg; width: 200px; height: 200px; display: grid; place-items: center; border-radius: 50%; background: conic-gradient(#ff9933 0 var(--batting-share), #55aaff var(--batting-share) 360deg); box-shadow: 0 14px 34px rgba(0, 0, 0, .24); }
        .batting-order-donut::before { content: ''; position: absolute; }
        .batting-order-donut-center { width: 118px; height: 118px; display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: 50%; background: #0d1a2d; box-shadow: inset 0 0 18px rgba(85, 170, 255, .12); }
        .batting-order-donut-center strong { color: #fff; font-family: 'Manrope', sans-serif; font-size: 1.72rem; line-height: 1; }
        .batting-order-donut-center span { margin-top: 6px; color: #aebed5; font-size: .75rem; text-transform: uppercase; letter-spacing: .11em; }
        .batting-order-legend { display: grid; gap: 12px; position: relative; }
        .batting-order-row { display: grid; grid-template-columns: 12px minmax(0, 1fr) auto; align-items: center; gap: 10px; min-height: 68px; padding: 12px 14px; border: 1px solid rgba(255, 255, 255, .08); border-radius: 14px; background: rgba(7, 20, 38, .52); }
        .batting-order-swatch { width: 10px; height: 42px; border-radius: 999px; }
        .batting-first .batting-order-swatch { background: #ff9933; }
        .fielding-first .batting-order-swatch { background: #55aaff; }
        .batting-order-row div { display: flex; flex-direction: column; gap: 3px; }
        .batting-order-row strong { color: #edf7ff; font-size: .92rem; }
        .batting-order-row div span { color: #aebed5; font-size: .78rem; }
        .batting-order-row b { color: #fff; font-family: 'Manrope', sans-serif; font-size: 1.45rem; font-variant-numeric: tabular-nums; }
        .batting-order-average-label { position: absolute; right: 14px; bottom: -17px; color: #91a1bd; font-size: .68rem; }
        @media (max-width: 640px) { .batting-order-chart { grid-template-columns: 1fr; justify-items: center; padding: 18px 14px 24px; } .batting-order-legend { width: 100%; } }
        @media (max-width: 640px) { .stat-card { flex-basis: min(276px, calc(100vw - 64px)); } }
        .footnote { color: #98a4bf; font-size: .78rem; line-height: 1.5; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def format_stat_value(metric: str, value: float) -> str:
    if metric in {"Bat Avg", "Bowl Avg"}:
        return f"{value:,.2f}"
    return f"{value:,.0f}" if value.is_integer() else f"{value:,.2f}"


def render_beautiful_dataframe(
    data: pd.DataFrame,
    *,
    height: int | None = None,
) -> None:
    table = data.loc[
        :,
        data.apply(
            lambda column: column.map(
                lambda value: not pd.isna(value)
                and (not isinstance(value, str) or bool(value.strip()))
            ).any()
        ),
    ].copy()
    labels = {
        "Sub-option": "Category",
        "Span": "Career span",
        "Mat": "Matches",
        "Runs": "Runs",
        "HS": "Highest score",
        "Bat Avg": "Batting average",
        "100s": "Centuries",
        "Wkts": "Wickets",
        "Bowl Avg": "Bowling average",
        "5w": "Five-wicket hauls",
        "Ct": "Catches",
    }
    table = table.rename(columns=labels)
    table_id = f"data-table-{next(TABLE_IDS)}"
    viewport_id = f"{table_id}-viewport"
    left_id = f"{table_id}-left"
    right_id = f"{table_id}-right"

    def format_cell(value: object, column: str) -> str:
        if pd.isna(value) or isinstance(value, str) and not value.strip():
            return "—"
        if column in {"Batting average", "Bowling average"}:
            return f"{float(value):,.2f}"
        if column in {
            "Matches",
            "Runs",
            "Centuries",
            "Wickets",
            "Five-wicket hauls",
            "Catches",
        } and pd.api.types.is_number(value):
            numeric_value = float(value)
            return f"{numeric_value:,.0f}" if numeric_value.is_integer() else f"{numeric_value:,.2f}"
        return str(value)

    headers = "".join(f"<th scope='col'>{escape(str(column))}</th>" for column in table.columns)
    rows = "".join(
        "<tr>"
        + "".join(
            f"<td>{escape(format_cell(row[column], column))}</td>"
            for column in table.columns
        )
        + "</tr>"
        for _, row in table.iterrows()
    )
    table_height = height or min(520, max(100, 42 * (len(table) + 1) + 12))
    st.html(
        f"""
        <style>
        #{table_id} {{ color: #eef7ff; }}
        #{table_id} .data-table-viewport {{
          max-height: {table_height}px; overflow: auto; overscroll-behavior: contain;
          border: 1px solid rgba(85, 170, 255, .34); border-radius: 14px;
          background: linear-gradient(145deg, #102947, #0d1c31 70%, #11233a);
          box-shadow: 0 14px 34px rgba(0, 0, 0, .2);
          scrollbar-width: none;
        }}
        #{table_id} .data-table-viewport::-webkit-scrollbar {{ height: 0; width: 7px; }}
        #{table_id} .data-table-viewport::-webkit-scrollbar-thumb {{ background: #3e6691; border-radius: 8px; }}
        #{table_id} table {{ width: max-content; min-width: 100%; border-collapse: separate; border-spacing: 0; font: 500 .86rem 'DM Sans', sans-serif; }}
        #{table_id} th, #{table_id} td {{ padding: 11px 15px; border-bottom: 1px solid rgba(164, 179, 216, .12); text-align: left; white-space: nowrap; font-variant-numeric: tabular-nums; }}
        #{table_id} th {{ position: sticky; top: 0; z-index: 1; background: linear-gradient(135deg, #1e5aaa, #174b84); color: #ffffff; font-size: .73rem; font-weight: 700; letter-spacing: .055em; text-transform: uppercase; }}
        #{table_id} td {{ color: #d4dcef; }}
        #{table_id} tbody tr:nth-child(even) {{ background: rgba(120, 139, 184, .07); }}
        #{table_id} tbody tr:hover {{ background: rgba(115, 177, 196, .13); }}
        #{table_id} tbody tr:last-child td {{ border-bottom: 0; }}
        #{table_id} td:first-child {{ color: #fff; font-weight: 600; }}
        </style>
        <div id="{table_id}">
          <div class="stat-card-controls">
            <button class="stat-arrow" id="{left_id}" type="button" aria-label="Scroll table left">&larr;</button>
            <button class="stat-arrow" id="{right_id}" type="button" aria-label="Scroll table right">&rarr;</button>
          </div>
          <div class="data-table-viewport" id="{viewport_id}" role="region" aria-label="Data table" tabindex="0">
            <table><thead><tr>{headers}</tr></thead><tbody>{rows}</tbody></table>
          </div>
          <script>
          (() => {{
            const viewport = document.getElementById("{viewport_id}");
            const leftArrow = document.getElementById("{left_id}");
            const rightArrow = document.getElementById("{right_id}");
            if (!viewport || !leftArrow || !rightArrow) return;
            function updateArrows() {{
              leftArrow.disabled = viewport.scrollLeft <= 0;
              rightArrow.disabled = viewport.scrollLeft + viewport.clientWidth >= viewport.scrollWidth - 1;
            }}
            leftArrow.addEventListener("click", () => viewport.scrollBy({{ left: -viewport.clientWidth * 0.8, behavior: "smooth" }}));
            rightArrow.addEventListener("click", () => viewport.scrollBy({{ left: viewport.clientWidth * 0.8, behavior: "smooth" }}));
            viewport.addEventListener("scroll", updateArrows, {{ passive: true }});
            window.addEventListener("resize", updateArrows);
            updateArrows();
          }})();
          </script>
        </div>
        """,
        unsafe_allow_javascript=True,
    )


def stat_card(
    data,
    metric: str,
    time_series: bool,
    show_team_flags: bool,
    card_index: int,
) -> str:
    records = data.loc[data[metric].notna(), ["Sub-option", metric]].copy()
    if records.empty:
        return ""

    records["Sub-option"] = records["Sub-option"].astype(str)
    records = records.sort_values(metric, ascending=False)

    accent = STAT_COLORS.get(metric, "#55aaff")
    title = escape(METRIC_LABELS.get(metric, metric))
    icon = STAT_ICONS.get(metric, "📊")
    highlight = records.iloc[0]
    highlight_label = str(highlight["Sub-option"])
    if show_team_flags and highlight_label.startswith("v "):
        highlight_label = highlight_label[2:]
    highlight_value = float(highlight[metric])

    card = [
        f'<article class="stat-card" style="--card-accent:{accent}">',
        f'<div class="stat-card-heading"><span class="stat-card-icon">{icon}</span>{title}</div>',
        '<div class="stat-card-highlight">',
        f'<strong>{format_stat_value(metric, highlight_value)}</strong>',
        f'<span>{escape(highlight_label)}</span>',
        '</div>',
    ]

    if time_series:
        values = data[metric].dropna().astype(float).tolist()
        if len(values) == 1:
            points = "0,34 240,34"
        else:
            minimum = min(values)
            spread = max(values) - minimum or 1
            points = " ".join(
                f"{index * 240 / (len(values) - 1):.1f},{58 - (value - minimum) / spread * 48:.1f}"
                for index, value in enumerate(values)
            )
        gradient_id = f"stat-gradient-{card_index}"
        card.append(
            f'<svg class="stat-sparkline" viewBox="0 0 240 64" role="img" aria-label="{title} trend">'
            f'<defs><linearGradient id="{gradient_id}" x1="0" x2="0" y1="0" y2="1">'
            f'<stop offset="0%" stop-color="{accent}" stop-opacity=".36"/>'
            f'<stop offset="100%" stop-color="{accent}" stop-opacity="0"/></linearGradient></defs>'
            f'<polygon points="0,64 {points} 240,64" fill="url(#{gradient_id})"/>'
            f'<polyline points="{points}" fill="none" stroke="{accent}" stroke-width="3" '
            'stroke-linecap="round" stroke-linejoin="round"/>'
            '</svg>'
        )
        first_label = escape(str(data["Sub-option"].iloc[0]))
        last_label = escape(str(data["Sub-option"].iloc[-1]))
        card.append(
            f'<div class="stat-card-foot"><span>{first_label}</span><span>{last_label}</span></div>'
        )
    else:
        visible_records = records.head(4)
        scale = max(float(records[metric].abs().max()), 1)
        card.append('<div class="stat-card-bars">')
        for _, row in visible_records.iterrows():
            label = str(row["Sub-option"])
            country = label[2:] if show_team_flags and label.startswith("v ") else label
            mark = TEAM_MARKS.get(country, "🏏") if show_team_flags else ""
            bar_color = "#ff9933" if float(row[metric]) < 0 else accent
            width = max(3, abs(float(row[metric])) / scale * 100)
            if show_team_flags:
                row_label = (
                    f'<span class="stat-bar-label" title="{escape(country, quote=True)}">'
                    f'<span class="team-mark">{mark}</span>{escape(country)}</span>'
                )
            else:
                row_label = (
                    f'<span class="stat-bar-label" title="{escape(label, quote=True)}">'
                    f'{escape(label)}</span>'
                )
            card.append(
                f'<div class="stat-bar-row">{row_label}'
                '<span class="stat-bar-track">'
                f'<span class="stat-bar-fill" style="width:{width:.1f}%;background:{bar_color}"></span>'
                '</span>'
                f'<span class="stat-bar-value">{format_stat_value(metric, float(row[metric]))}</span>'
                '</div>'
            )
        card.append('</div>')

    card.append('</article>')
    return "".join(card)


def render_stat_cards(
    data,
    time_series: bool = False,
    show_team_flags: bool = False,
    key: str = "stats",
) -> None:
    metrics = metric_options(data)
    if not metrics:
        st.info("No numeric statistics are available to chart in this dataset.")
        return

    carousel_key = re.sub(r"[^a-zA-Z0-9_-]", "-", key)
    carousel_id = f"stat-carousel-{carousel_key}"
    viewport_id = f"stat-viewport-{carousel_key}"
    left_id = f"stat-left-{carousel_key}"
    right_id = f"stat-right-{carousel_key}"
    cards = [
        stat_card(data, metric, time_series, show_team_flags, index)
        for index, metric in enumerate(metrics)
    ]
    st.html(
        f"""
        <div class="stat-card-carousel" id="{carousel_id}">
          <div class="stat-card-controls">
            <button class="stat-arrow" id="{left_id}" type="button" aria-label="Scroll statistics left">&larr;</button>
            <button class="stat-arrow" id="{right_id}" type="button" aria-label="Scroll statistics right">&rarr;</button>
          </div>
          <div class="stat-card-viewport" id="{viewport_id}">{"".join(cards)}</div>
          <script>
          (() => {{
            const root = document.getElementById("{carousel_id}");
            const viewport = document.getElementById("{viewport_id}");
            const leftArrow = document.getElementById("{left_id}");
            const rightArrow = document.getElementById("{right_id}");
            if (!root || root.dataset.controlsReady) return;
            root.dataset.controlsReady = "true";
            function updateArrows() {{
              leftArrow.disabled = viewport.scrollLeft <= 0;
              rightArrow.disabled = viewport.scrollLeft + viewport.clientWidth >= viewport.scrollWidth - 1;
            }}
            leftArrow.addEventListener("click", () => viewport.scrollBy({{ left: -viewport.clientWidth * 0.8, behavior: "smooth" }}));
            rightArrow.addEventListener("click", () => viewport.scrollBy({{ left: viewport.clientWidth * 0.8, behavior: "smooth" }}));
            viewport.addEventListener("scroll", updateArrows, {{ passive: true }});
            window.addEventListener("resize", updateArrows);
            updateArrows();
          }})();
          </script>
        </div>
        """,
        unsafe_allow_javascript=True,
    )


@st.dialog("Dataset details", width="large")
def render_dataset_dialog(
    filename: str,
    chart_type: str = "bar",
    show_team_flags: bool = False,
    include_explorer: bool = False,
) -> None:
    data = load_dataset(filename)
    st.subheader(dataset_label(filename))
    visible_data = data
    if include_explorer:
        available_options = data["Sub-option"].dropna().astype(str).drop_duplicates().tolist()
        selected_option = st.selectbox(
            "Filter by option",
            ["All options", *available_options],
            key=f"dataset-modal-filter-{filename}",
        )
        if selected_option != "All options":
            visible_data = data.loc[data["Sub-option"].astype(str) == selected_option]

    if show_team_flags:
        st.caption("Country and cricket team markers identify each opponent.")
    render_stat_cards(
        visible_data,
        time_series=chart_type == "line",
        show_team_flags=show_team_flags,
        key=f"dataset-modal-{filename}",
    )
    render_beautiful_dataframe(visible_data)
    if include_explorer:
        st.markdown(
            '<div class="footnote">Source: the CSV files in sachin_csv/. Numeric columns are converted for charting; the source scorecard values remain visible in each table.</div>',
            unsafe_allow_html=True,
        )


def render_dataset_section(
    title: str,
    description: str,
    filenames: list[str],
    key: str,
    chart_type: str = "bar",
    show_team_flags: bool = False,
) -> None:
    st.header(title)
    st.caption(description)
    with st.container(key=f"{key}-dataset-grid"):
        for start in range(0, len(filenames), 3):
            option_columns = st.columns(3, gap="medium")
            for column, filename in zip(option_columns, filenames[start : start + 3]):
                with column:
                    if st.button(
                        dataset_label(filename),
                        key=f"{key}-option-{filename}",
                        type="secondary",
                        use_container_width=True,
                    ):
                        render_dataset_dialog(
                            filename,
                            chart_type=chart_type,
                            show_team_flags=show_team_flags,
                        )
