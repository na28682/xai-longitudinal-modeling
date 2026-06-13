# DarkBrickProductions YouTube Channel Analysis

**Extension of a university project (Coding Assignment 2: Data Curation and Analysis)**

## Overview

This project analyzes lifetime view data from the YouTube channel
**DarkBrickProductions** (LEGO stop-motion animation), exported from YouTube
Studio's analytics dashboard. The analysis covers data cleaning, exploratory
visualization, and time-series causality testing (Granger Causality Matrix,
ADF stationarity testing).

## Data

All raw data is in `data/`:

- `Chart_data.csv` — daily cumulative view counts per video (1490 videos,
  14,960 rows). Columns: Date, Content (video ID), Video title, Video publish
  time, Duration (seconds), Views.
- `Table_data.csv` — lifetime channel-wide summary metrics (total views,
  watch time, subscribers, impressions, CTR).
- `Totals.csv` — total channel views by date.
- `calendartest.csv` — calendar lookup table (weekday/month) for each date.
- `high_days.csv` — flags for unusually high-performance days.

## Analysis

The main script is `coding_assignment_2_data_curation_and_analysis_FINAL.py`.

Steps performed:

1. **Data cleaning** — convert date columns to datetime, coerce
   Views/Duration to numeric, drop invalid rows, and engineer new features
   (`Year`, `Month`, `Duration_minutes`, `Views_per_minute`).
2. **Lifetime views over time** — visualize total channel views, showing a
   clear engagement peak around Q3 2020 - early 2021.
3. **Duration vs. views** — scatter plot exploring whether video length
   relates to view count (no strong linear relationship found).
4. **Weekday analysis** — merges `Totals.csv`, `calendartest.csv`, and
   `high_days.csv` to compare average daily views by day of week.
5. **Stationarity testing (ADF)** — Augmented Dickey-Fuller test on the daily
   views series to check stationarity before causal modeling.
6. **Granger Causality testing** — tests whether past total views
   Granger-cause flagged "high-performance" days, including a small
   Granger Causality Matrix (p-values) for Views vs. high_performance.

## Outputs

Generated charts and processed data are in `outputs/`:

- `lifetime_views.png`
- `duration_vs_views.png`
- `avg_views_by_weekday.png`
- `processed_youtube_data.csv` — cleaned dataset

## How to run

```bash
pip install pandas numpy matplotlib statsmodels
python coding_assignment_2_data_curation_and_analysis_FINAL.py
```

Run from the `data/` directory, or update the file paths in the script
accordingly.
