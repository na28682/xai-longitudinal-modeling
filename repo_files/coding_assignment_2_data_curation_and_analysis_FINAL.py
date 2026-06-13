# -*- coding: utf-8 -*-
"""Coding Assignment 2: Data Curation and Analysis (Extended)

DarkBrickProductions YouTube Channel Analysis
Extended with Granger Causality testing, stationarity testing (ADF),
and supplemental calendar / high-performance-day datasets.

**Introduction:**

The highlight of the last ten years of my life has been having a YouTube
channel focused on creating LEGO Stop-Motion animated films. My YouTube
channel is called DarkBrickProductions. The exciting aspect of this project
was using data from my YouTube channel over the years to understand trends
in video engagement, both at the individual video level and across the
channel as a whole. I collected the data through YouTube Studio's analytics
dashboard, filtering to Lifetime views and exporting to CSV. I chose this
dataset because I wanted to see where the channel peaked in engagement, where
it underperformed, and how it compares now that the channel has gone inactive
relative to its past. The dataset has 1490 unique videos tracked daily
(14,960 rows) across six columns.

For context, the channel can be found at YouTube.com/DarkBrickProductions.

**Data dictionary (Chart_data.csv):**
- Date: the date the view-count snapshot was recorded (2017 - present)
- Content: unique video ID
- Video title: title of the video
- Video publish time: the date the video was originally published
- Duration: video length in seconds
- Views: cumulative views recorded as of "Date"

**Additional files used in this extension:**
- Totals.csv: total channel views by date
- calendartest.csv: calendar lookup (weekday/month) for each date
- high_days.csv: flags for unusually high-performance days
- Table_data.csv: lifetime channel-wide summary metrics
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from statsmodels.tsa.stattools import adfuller, grangercausalitytests

# ---------------------------------------------------------------------------
# 1. LOAD & CLEAN THE PRIMARY DATASET
# ---------------------------------------------------------------------------
raw_df = pd.read_csv("Chart_data.csv")
df = raw_df.copy()

print("Initial dataframe:")
print(df.head())
print(df.shape)

# Data cleaning: convert types, engineer new variables, drop invalid rows.
# - Date and Video publish time were stored as strings -> converted to datetime
#   so we can do date-based grouping, filtering, and time-series analysis.
# - Views and Duration were coerced to numeric (errors='coerce' turns any
#   non-numeric/garbled entries into NaN so they can be cleanly dropped).
# - Year/Month engineered from Date for grouping.
# - Duration_minutes and Views_per_minute engineered as new analytical metrics.
df['Date'] = pd.to_datetime(df['Date'])
df['Video publish time'] = pd.to_datetime(df['Video publish time'])
df['Views'] = pd.to_numeric(df['Views'], errors='coerce')
df['Duration'] = pd.to_numeric(df['Duration'], errors='coerce')

df['Year'] = df['Date'].dt.year
df['Month'] = df['Date'].dt.month
df['Duration_minutes'] = df['Duration'] / 60
df['Views_per_minute'] = df['Views'] / df['Duration_minutes']

# Remove rows with invalid/missing data and non-positive durations or views
df = df[df['Duration'] > 0]
df = df.dropna()
df = df[df['Views'] > 0]

df.to_csv("processed_youtube_data.csv", index=False)

print("\nCleaned dataframe:")
print(df.head())
print(df.shape)

print("\nDescriptive statistics:")
print(df[['Views', 'Duration_minutes', 'Views_per_minute']].describe())

# ---------------------------------------------------------------------------
# 2. CHANNEL-WIDE LIFETIME VIEWS OVER TIME
# ---------------------------------------------------------------------------
daily_views = df.groupby('Date')['Views'].sum()

plt.figure(figsize=(10, 5))
plt.plot(daily_views)
plt.title("DarkBrickProductions Lifetime Views")
plt.xlabel("Date")
plt.ylabel("Total Views")
plt.tight_layout()
plt.savefig("lifetime_views.png", dpi=150)
plt.show()

"""The lifetime views chart shows total recorded views across the channel
over time. Views begin to climb noticeably near the end of 2020 (Q3 2020),
which lines up with a period of more active uploads. A small subset of
videos appears to be driving a disproportionate share of total views,
showing strong inequality in content performance."""

# ---------------------------------------------------------------------------
# 3. DURATION VS VIEWS
# ---------------------------------------------------------------------------
plt.figure(figsize=(8, 5))
plt.scatter(df['Duration_minutes'], df['Views'], alpha=0.4)
plt.title("Video Duration vs Views")
plt.xlabel("Duration (minutes)")
plt.ylabel("Views")
plt.tight_layout()
plt.savefig("duration_vs_views.png", dpi=150)
plt.show()

"""Most videos cluster at low view counts regardless of duration. Each dot
represents a single daily snapshot of a video. Shorter videos (around 3
minutes) appear to reach the highest view totals (300-400+), but overall
there is no clear linear relationship between duration and views."""

# ---------------------------------------------------------------------------
# 4. SUPPLEMENTAL DATA: TOTALS, CALENDAR, AND HIGH-PERFORMANCE DAYS
# ---------------------------------------------------------------------------
totals = pd.read_csv("Totals.csv")
calendar = pd.read_csv("calendartest.csv")
high_days = pd.read_csv("high_days.csv")
table_data = pd.read_csv("Table_data.csv")

totals['Date'] = pd.to_datetime(totals['Date'])
calendar['Date'] = pd.to_datetime(calendar['Date'])
high_days['Date'] = pd.to_datetime(high_days['Date'])

# Merge into a single time series for the channel: daily total views,
# the day of week / month, and whether that day was flagged high-performance
merged = totals.merge(calendar, on='Date', how='left')
merged = merged.merge(high_days, on='Date', how='left')
merged['high_performance'] = merged['high_performance'].fillna(0).astype(int)
merged = merged.sort_values('Date').reset_index(drop=True)

print("\nMerged daily totals dataset:")
print(merged.head())

print("\nLifetime channel summary (Table_data.csv):")
print(table_data)

# Average daily views by weekday
weekday_avg = merged.groupby('weekday')['Views'].mean().sort_values(ascending=False)
print("\nAverage daily views by weekday:")
print(weekday_avg)

plt.figure(figsize=(8, 5))
weekday_avg.plot(kind='bar')
plt.title("Average Daily Views by Weekday")
plt.xlabel("Weekday")
plt.ylabel("Average Views")
plt.tight_layout()
plt.savefig("avg_views_by_weekday.png", dpi=150)
plt.show()

"""Grouping daily total views by weekday highlights whether certain days
of the week consistently see more engagement. This can help inform when
new content should be released to maximize visibility."""

# ---------------------------------------------------------------------------
# 5. STATIONARITY TESTING (ADF) - Granger Causality Matrix concepts
# ---------------------------------------------------------------------------
# Before running a Granger Causality test, the time series should be checked
# for stationarity using the Augmented Dickey-Fuller (ADF) test.
# A low p-value (< 0.05) indicates the series is stationary.

views_series = merged['Views']

adf_result = adfuller(views_series.dropna())
print("\nADF Test on daily total Views:")
print(f"ADF Statistic: {adf_result[0]:.4f}")
print(f"p-value: {adf_result[1]:.4f}")
if adf_result[1] < 0.05:
    print("Result: Series is stationary (reject null hypothesis)")
else:
    print("Result: Series is non-stationary. Differencing applied below.")

# If non-stationary, difference the series to make it stationary
views_diff = views_series.diff().dropna()
adf_result_diff = adfuller(views_diff)
print("\nADF Test on differenced Views series:")
print(f"ADF Statistic: {adf_result_diff[0]:.4f}")
print(f"p-value: {adf_result_diff[1]:.4f}")

# ---------------------------------------------------------------------------
# 6. GRANGER CAUSALITY TEST
# ---------------------------------------------------------------------------
# Question: Do past daily total Views Granger-cause whether a day is flagged
# as a "high_performance" day? In other words, does knowing the recent
# history of total views improve our ability to predict/explain
# high-performance days, beyond what high_performance's own past tells us?
#
# grangercausalitytests expects a 2-column array: [target, predictor]
# i.e. does column 2 (Views) Granger-cause column 1 (high_performance)?

gc_data = merged[['high_performance', 'Views']].diff().dropna()
# Re-add a small constant variation check - use differenced data for stationarity
gc_data = gc_data.replace([np.inf, -np.inf], np.nan).dropna()

max_lag = 1
print("\nGranger Causality Test: Do Views Granger-cause high_performance flags?")
try:
    gc_results = grangercausalitytests(gc_data, maxlag=max_lag, verbose=True)
except Exception as e:
    print(f"Granger causality test could not be completed: {e}")

"""Interpretation: For each lag tested, the F-test p-value indicates whether
past values of Views add significant predictive information about
high_performance days, beyond the information already contained in
high_performance's own past values. A p-value below 0.05 at a given lag
would suggest that Views Granger-causes high_performance at that lag --
meaning a Granger Cause exists and helps reduce forecasting error. A p-value
above 0.05 indicates we fail to reject the null hypothesis, i.e. Views does
not Granger-cause high_performance at that lag, and past Views are not
reliable for predicting that day's high-performance status."""

# ---------------------------------------------------------------------------
# 7. GRANGER CAUSALITY MATRIX (Bivariate System Example)
# ---------------------------------------------------------------------------
# Build a small Granger Causality Matrix comparing Views (Y1) against
# itself and against high_performance (X1), following the bivariate-system
# / matrix concept (rows = dependent variables, columns = predictor variables).

variables = ['Views', 'high_performance']
gcm = pd.DataFrame(index=variables, columns=variables, dtype=float)

diff_data = merged[variables].diff().dropna()
diff_data = diff_data.replace([np.inf, -np.inf], np.nan).dropna()

for target in variables:
    for predictor in variables:
        if target == predictor:
            gcm.loc[target, predictor] = 0.0
            continue
        test_pair = diff_data[[target, predictor]]
        try:
            result = grangercausalitytests(test_pair, maxlag=1, verbose=False)
            # take the p-value from the ssr F-test at lag 1
            p_value = result[1][0]['ssr_ftest'][1]
            gcm.loc[target, predictor] = round(p_value, 4)
        except Exception:
            gcm.loc[target, predictor] = np.nan

print("\nGranger Causality Matrix (p-values, lag=1):")
print(gcm)
print("\nNote: lower p-values (< 0.05) suggest the column variable")
print("Granger-causes the row variable.")

# ---------------------------------------------------------------------------
# 8. SUMMARY
# ---------------------------------------------------------------------------
print("\n=== SUMMARY ===")
print(f"Total videos analyzed: {df['Content'].nunique()}")
print(f"Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")
print(f"Total cumulative views (Table_data.csv): {table_data['Views'].iloc[0]}")
print(f"Highest single-day total views: {merged['Views'].max()} on "
      f"{merged.loc[merged['Views'].idxmax(), 'Date'].date()}")
print(f"Number of high-performance days flagged: {merged['high_performance'].sum()}")
