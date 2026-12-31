from html import escape

import pandas as pd
import streamlit as st

from dashboard.components import (
    apply_dashboard_theme,
    render_beautiful_dataframe,
    render_dataset_section,
    render_dataset_dialog,
    render_stat_cards,
    stat_card,
)
from dashboard.data import (
    CONTEXT_DATASETS,
    DASHBOARD_DATASETS,
    FORMAT_DATASET,
    METRIC_LABELS,
    OPPOSITION_DATASET,
    PRIMARY_DATASET,
    SITUATION_DATASETS,
    dataset_label,
    load_dataset,
    load_quotes,
    metric_options,
)


def render_quote_marquee() -> None:
    try:
        quotes = load_quotes()
    except (OSError, ValueError) as error:
        st.error(f"Unable to load the cricket quotes: {error}")
        st.stop()

    quote_items = "".join(
        f'<span class="quote-marquee-item"><span class="quote-marquee-mark" aria-hidden="true">“</span>{escape(quote)}<span class="quote-marquee-mark" aria-hidden="true">”</span></span>'
        for quote in quotes
    )
    st.markdown(
        f'<div class="quote-marquee" aria-label="Quotes about Sachin Tendulkar"><div class="quote-marquee-track"><div class="quote-marquee-group">{quote_items}</div><div class="quote-marquee-group" aria-hidden="true">{quote_items}</div></div></div>',
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(
        '<div class="eyebrow">Sachin Tendulkar · International career</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-title">A career, across<br>every angle.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-copy">Explore the full career record through time, formats, match conditions, results, and opponents. Choose a statistic to compare any group, or browse every source CSV at the end.</div>',
        unsafe_allow_html=True,
    )


def render_career_overview() -> None:
    try:
        career = load_dataset("sachin_career_averages.csv").iloc[0]
    except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
        st.error(f"Unable to load the dashboard data: {error}")
        st.stop()

    headline_columns = st.columns(4)
    headline_columns[0].metric("🎟️ Matches", f"{int(career['Mat']):,}")
    headline_columns[1].metric("🏏 International runs", f"{int(career['Runs']):,}")
    headline_columns[2].metric("📈 Batting average", f"{career['Bat Avg']:.2f}")
    headline_columns[3].metric("💯 Centuries", f"{int(career['100s']):,}")


@st.dialog("Opposition statistics", width="large")
def render_opposition_dialog(country: str) -> None:
    try:
        opposition_data = load_dataset(OPPOSITION_DATASET)
    except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
        st.error(f"Unable to load the opposition data: {error}")
        st.stop()

    opponent = opposition_data.loc[
        opposition_data["Sub-option"].astype(str) == f"v {country}"
    ]
    if opponent.empty:
        st.error(f"No opposition statistics are available for {country}.")
        return

    row = opponent.iloc[0]
    st.subheader(country)
    st.caption(f"Career span: {row['Span']}")
    stats = [
        ("Matches", "Mat"),
        ("Runs", "Runs"),
        ("Highest score", "HS"),
        ("Batting average", "Bat Avg"),
        ("Centuries", "100s"),
        ("Wickets", "Wkts"),
        ("Bowling average", "Bowl Avg"),
        ("Five-wicket hauls", "5w"),
        ("Catches", "Ct"),
    ]
    for start in range(0, len(stats), 4):
        stat_columns = st.columns(4)
        for column, (label, metric) in zip(stat_columns, stats[start : start + 4]):
            with column:
                st.metric(label, format_year_stat(row[metric], metric))


@st.dialog("Opposition ranking", width="large")
def render_opposition_metric_dialog(metric: str) -> None:
    try:
        opposition_data = load_dataset(OPPOSITION_DATASET)
    except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
        st.error(f"Unable to load the opposition data: {error}")
        st.stop()

    if metric not in metric_options(opposition_data):
        st.error(f"No opposition ranking is available for {metric}.")
        return

    ranked_data = opposition_data.loc[
        opposition_data[metric].notna(), ["Sub-option", metric]
    ].sort_values(metric, ascending=False, kind="stable").copy()
    ranked_data["Sub-option"] = ranked_data["Sub-option"].map(
        lambda label: label[2:] if label.startswith("v ") else label
    )
    ranked_data = ranked_data.rename(columns={"Sub-option": "Opposition"})
    ranked_data.insert(0, "Rank", range(1, len(ranked_data) + 1))

    st.subheader(f"{METRIC_LABELS.get(metric, metric)} by opposition")
    st.caption("Ranked from highest to lowest.")
    render_beautiful_dataframe(ranked_data)


def render_opposition_metric_cards(data: pd.DataFrame) -> None:
    available_metrics = metric_options(data)
    preferred_order = ("Runs", "Bat Avg", "100s", "Mat", "Ct", "Wkts", "5w")
    metrics = [metric for metric in preferred_order if metric in available_metrics]
    metrics.extend(
        metric
        for metric in available_metrics
        if metric not in preferred_order and metric != "Bowl Avg"
    )

    for start in range(0, len(metrics), 4):
        metric_columns = st.columns(4)
        for card_index, (column, metric) in enumerate(
            zip(metric_columns, metrics[start : start + 4]),
            start=start,
        ):
            title = METRIC_LABELS.get(metric, metric)
            card_key = f"opposition-ranking-{metric.lower().replace(' ', '-')}"
            with column:
                st.html(stat_card(data, metric, False, True, card_index))
                if st.button(
                    "View full list",
                    key=card_key,
                    help=f"Open the full {title.lower()} ranking by opposition.",
                ):
                    render_opposition_metric_dialog(metric)


def render_opposition_section() -> None:
    st.header("Opposition")
    st.caption("Browse the opposition stat cards and open a full ranking, or choose a team for its scorecard.")

    try:
        opposition_data = load_dataset(OPPOSITION_DATASET)
    except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
        st.error(f"Unable to load the opposition data: {error}")
        st.stop()

    render_opposition_metric_cards(opposition_data)

    st.caption("Choose an opposing team")
    countries = [
        label[2:] if label.startswith("v ") else label
        for label in opposition_data["Sub-option"].dropna().astype(str)
    ]
    for start in range(0, len(countries), 5):
        country_columns = st.columns(5)
        for column, country in zip(country_columns, countries[start : start + 5]):
            with column:
                if st.button(
                    country,
                    key=f"opposition-country-{country}",
                    use_container_width=True,
                ):
                    render_opposition_dialog(country)


def render_batting_order() -> None:
    try:
        primary_data = load_dataset(PRIMARY_DATASET)
    except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
        st.error(f"Unable to load the dashboard data: {error}")
        st.stop()

    st.header("Batting first or fielding first?")
    st.caption("Compare Sachin's record in these two match situations.")

    bat_first = primary_data.loc[primary_data["Sub-option"] == "Batting first"].iloc[0]
    field_first = primary_data.loc[primary_data["Sub-option"] == "Fielding first"].iloc[0]
    total_matches = int(bat_first["Mat"] + field_first["Mat"])
    batting_share = int(round(float(bat_first["Mat"]) / total_matches * 100))
    fielding_share = 100 - batting_share

    st.markdown(
        f"""
        <div class="batting-order-chart" role="img"
             aria-label="Share of matches: Batting first {batting_share} percent; Fielding first {fielding_share} percent">
          <div class="batting-order-donut"
               style="--batting-share: {batting_share * 3.6}deg;">
            <div class="batting-order-donut-center">
              <strong>{total_matches:,}</strong>
              <span>matches</span>
            </div>
          </div>
          <div class="batting-order-legend">
            <div class="batting-order-row batting-first">
              <span class="batting-order-swatch"></span>
              <div>
                <strong>Batting first</strong>
                <span>{int(bat_first["Mat"]):,} matches · {batting_share}%</span>
              </div>
              <b>{bat_first["Bat Avg"]:.2f}</b>
            </div>
            <div class="batting-order-row fielding-first">
              <span class="batting-order-swatch"></span>
              <div>
                <strong>Fielding first</strong>
                <span>{int(field_first["Mat"]):,} matches · {fielding_share}%</span>
              </div>
              <b>{field_first["Bat Avg"]:.2f}</b>
            </div>
            <div class="batting-order-average-label">Batting average</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_stat_cards(primary_data, key="batting-order")


def format_year_stat(value, metric: str) -> str:
    if pd.isna(value):
        return "—"
    if isinstance(value, str):
        return value
    numeric_value = float(value)
    if metric in {"Bat Avg", "Bowl Avg"}:
        return f"{numeric_value:.2f}"
    return f"{int(numeric_value):,}" if numeric_value.is_integer() else f"{numeric_value:,.2f}"


@st.dialog("Yearly scorecard", width="large")
def render_year_dialog(year: int) -> None:
    try:
        year_data = load_dataset("sachin_by_year.csv")
    except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
        st.error(f"Unable to load the yearly scorecard: {error}")
        st.stop()

    year_data["Year"] = year_data["Sub-option"].str.extract(r"(\d{4})").astype(int)
    year_rows = year_data.loc[year_data["Year"] == year]
    if year_rows.empty:
        st.error(f"No scorecard is available for {year}.")
        return

    selected_row = year_rows.iloc[0]
    st.subheader(f"{year} scorecard")
    year_stats = [
        ("Matches", "Mat"),
        ("Runs", "Runs"),
        ("Highest score", "HS"),
        ("Batting average", "Bat Avg"),
        ("Centuries", "100s"),
        ("Wickets", "Wkts"),
        ("Bowling average", "Bowl Avg"),
        ("Catches", "Ct"),
    ]
    for start in range(0, len(year_stats), 4):
        stat_columns = st.columns(4)
        for column, (label, metric) in zip(stat_columns, year_stats[start : start + 4]):
            with column:
                st.metric(label, format_year_stat(selected_row[metric], metric))

    scorecard = selected_row.drop(labels=["Sub-option"]).to_frame().T
    scorecard = scorecard[
        ["Year", *[column for column in scorecard.columns if column != "Year"]]
    ]
    render_beautiful_dataframe(scorecard)


def render_yearly_performance() -> None:
    st.header("Year-by-year performance")
    st.caption("Runs across every calendar year. Choose a year to open its scorecard.")

    year_data = load_dataset("sachin_by_year.csv").copy()
    year_data["Year"] = year_data["Sub-option"].str.extract(r"(\d{4})").astype(int)
    year_data = year_data.sort_values("Year")
    years = year_data["Year"].tolist()

    yearly_runs = year_data.assign(Year=year_data["Year"].astype(str)).set_index("Year")[["Runs"]]
    st.line_chart(yearly_runs, height=360, color="#ff9933")
    st.markdown("**Select a year**")

    with st.container(key="year-selector"):
        for start in range(0, len(years), 6):
            year_columns = st.columns(6, gap="small")
            for column, year in zip(year_columns, years[start : start + 6]):
                with column:
                    if st.button(
                        str(year),
                        key=f"year-button-{year}",
                        type="secondary",
                        use_container_width=True,
                    ):
                        render_year_dialog(int(year))


def render_data_explorer() -> None:
    st.header("Explore included datasets")
    st.caption("Search and inspect the dashboard datasets directly, including every row and column.")

    if not DASHBOARD_DATASETS:
        st.error("No CSV files were found in sachin_csv/.")
        st.stop()

    with st.container(key="explorer-dataset-grid"):
        for start in range(0, len(DASHBOARD_DATASETS), 3):
            option_columns = st.columns(3, gap="medium")
            for column, filename in zip(
                option_columns,
                DASHBOARD_DATASETS[start : start + 3],
            ):
                with column:
                    if st.button(
                        dataset_label(filename),
                        key=f"explorer-option-{filename}",
                        type="secondary",
                        use_container_width=True,
                    ):
                        render_dataset_dialog(
                            filename,
                            show_team_flags=filename == OPPOSITION_DATASET,
                            include_explorer=True,
                        )


def render_formats_section() -> None:
    try:
        format_data = load_dataset(FORMAT_DATASET)
    except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
        st.error(f"Unable to load the formats data: {error}")
        st.stop()

    st.header("Formats")
    st.caption("Compare Sachin's record across Test, ODI, and Twenty20 cricket.")
    render_stat_cards(format_data, key="formats")


def render_dashboard() -> None:
    st.set_page_config(
        page_title="Sachin Tendulkar | Career dashboard",
        page_icon="🏏",
        layout="wide",
    )
    apply_dashboard_theme()
    render_quote_marquee()
    render_header()
    render_career_overview()

    st.divider()
    render_formats_section()

    st.divider()
    render_opposition_section()

    st.divider()
    render_yearly_performance()

    st.divider()
    render_batting_order()

    st.divider()
    render_dataset_section(
        "Match conditions and competitions",
        "Explore performance by location, captaincy, continent, host country, tournament, innings, and match context.",
        CONTEXT_DATASETS,
        "context",
    )

    st.divider()
    render_dataset_section(
        "Situations and results",
        "See how toss decisions, batting sequence, and match outcomes relate to the scorecard.",
        SITUATION_DATASETS,
        "situations",
    )

    st.divider()
    render_data_explorer()
    st.caption("Historical statistics sourced from ESPNcricinfo.")
