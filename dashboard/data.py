import json
from pathlib import Path

import pandas as pd
import streamlit as st


DATA_DIR = Path(__file__).resolve().parents[1] / "sachin_csv"
QUOTES_FILE = Path(__file__).resolve().parent / "quotes.json"
NUMERIC_COLUMNS = (
    "Mat",
    "Runs",
    "Bat Avg",
    "100s",
    "Wkts",
    "Bowl Avg",
    "5w",
    "Ct",
)
METRIC_LABELS = {
    "Mat": "Matches",
    "Runs": "Runs",
    "Bat Avg": "Batting average",
    "100s": "Centuries",
    "Wkts": "Wickets",
    "Bowl Avg": "Bowling average",
    "5w": "Five-wicket hauls",
    "Ct": "Catches",
}

FORMAT_DATASET = "sachin_format.csv"
CONTEXT_DATASETS = [
    "sachin_home_vs_away.csv",
    "sachin_captains.csv",
    "sachin_is_captain_is_not_captain.csv",
    "sachin_in_continent.csv",
    "sachin_in_host_country.csv",
    "sachin_in_finals.csv",
    "sachin_in_major_trophies.csv",
    "sachin_in_match_number_per_series.csv",
    "sachin_in_match_type.csv",
    "sachin_in_team_innings.csv",
    "sachin_in_tournament_type.csv",
]
SITUATION_DATASETS = [
    "sachin_match_result.csv",
    "sachin_result_and_batting_sequence.csv",
    "sachin_toss.csv",
    "sachin_toss_and_batting_sequence.csv",
]
PRIMARY_DATASET = "sachin_batting_first_vs_fielding_first.csv"
OPPOSITION_DATASET = "sachin_vs_opposition.csv"
IGNORED_DATASETS = {
    "sachin_by_season.csv",
    "sachin_in_match_innings.csv",
}
DASHBOARD_DATASETS = sorted(
    path.name for path in DATA_DIR.glob("*.csv") if path.name not in IGNORED_DATASETS
)


def dataset_label(filename: str) -> str:
    if filename == "sachin_in_finals.csv":
        return "Phases of tournament"
    return Path(filename).stem.replace("sachin_", "").replace("_", " ").title()


@st.cache_data
def load_dataset(filename: str) -> pd.DataFrame:
    path = DATA_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"Could not find the data file: {path}")

    data = pd.read_csv(path, encoding="utf-8-sig")
    if "Sub-option" not in data.columns:
        raise ValueError(f"{filename} is missing the expected 'Sub-option' column.")

    for column in NUMERIC_COLUMNS:
        if column in data.columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")

    if filename == "sachin_in_finals.csv":
        phase_labels = {
            "tournament finals": "Finals",
            "tournament semi-finals": "Semi-finals",
            "tournament quarter-finals": "Quarter-finals",
            "finals": "Finals",
            "semi-finals": "Semi-finals",
            "quarter-finals": "Quarter-finals",
        }
        data["Sub-option"] = data["Sub-option"].astype(str).str.strip().str.lower()
        data["Sub-option"] = data["Sub-option"].replace(phase_labels)

    if filename == PRIMARY_DATASET:
        scenario_labels = {
            "matches batting first": "Batting first",
            "matches fielding first": "Fielding first",
        }
        data["Sub-option"] = data["Sub-option"].astype(str).str.strip().str.lower()
        data["Sub-option"] = data["Sub-option"].map(scenario_labels)

    return data


@st.cache_data
def load_quotes() -> list[str]:
    with QUOTES_FILE.open(encoding="utf-8") as quotes_file:
        quotes = json.load(quotes_file)

    if not isinstance(quotes, list) or not quotes or not all(
        isinstance(quote, str) and quote.strip() for quote in quotes
    ):
        raise ValueError(f"{QUOTES_FILE} must contain a non-empty JSON array of quote strings.")

    return quotes


def metric_options(data: pd.DataFrame) -> list[str]:
    preferred_order = (
        "Runs",
        "Bat Avg",
        "100s",
        "Mat",
        "Wkts",
        "Bowl Avg",
        "Ct",
        "5w",
    )
    return [
        column
        for column in preferred_order
        if column in data.columns and data[column].notna().any()
    ]
