# Sachin Tendulkar Career Dashboard

An interactive Streamlit dashboard for exploring Sachin Tendulkar's international cricket career through career totals, formats, opposition records, yearly performances, match conditions, and results.

The dashboard uses CSV data sourced from ESPNcricinfo and is served with a dark, cricket-inspired interface.

## Features

- Career headline statistics: matches, international runs, batting average, and centuries
- Comparison across Test, ODI, and Twenty20 formats
- Opponent rankings and individual opposition scorecards
- Year-by-year runs chart with selectable yearly scorecards
- Batting-first versus fielding-first breakdown
- Statistics grouped by location, captaincy, continent, tournament, innings, toss, and match result
- Searchable dataset explorer for all included CSV files
- Rotating cricket quotes

## Requirements

- Python 3.9 or newer
- pandas
- Streamlit

## Installation

From the project directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Running the Dashboard

```powershell
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

## Project Structure

```text
cricket-player-dataset/
|-- app.py                 # Streamlit application entry point
|-- requirements.txt       # Python dependencies
|-- dashboard/
|   |-- components.py      # Reusable UI components and dashboard theme
|   |-- data.py            # Dataset definitions and CSV loading helpers
|   |-- views.py           # Dashboard sections and interactions
|   `-- quotes.json        # Quotes displayed in the marquee
`-- sachin_csv/            # Career statistics in CSV format
```

## Data

CSV files contain career statistics such as matches, runs, batting average, centuries, wickets, bowling average, catches, and other category-specific fields. `dashboard/data.py` validates and normalizes the CSV data when it is loaded.

The source statistics are historical career data from ESPNcricinfo. Because the data is stored locally, no API key or external database connection is required.

## Customization

- Add or update CSV files in `sachin_csv/`.
- Update the quote list in `dashboard/quotes.json`.
- Adjust dashboard sections and interactions in `dashboard/views.py`.
- Change the theme and reusable components in `dashboard/components.py`.
