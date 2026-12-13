# What the Capital Bikeshare clock looks like, and what the weather does to it

Every hour of the Washington DC bike-share system for two years: 3,292,679 rides across 17,379 hourly
records, 1 January 2011 to 31 December 2012, with the weather and calendar columns the dataset authors
attached to each hour.

**Live dashboard:** https://haniahendy.github.io/bike-demand-dashboard/

The question: how much of bike demand is the commute, how much is the calendar, and what does bad
weather actually cost at the same hour of the same kind of day?

## What the page does

One HTML file, no server and no CDN: plotly.js, all 17,379 hours and the page code are inlined.

- A heatmap of mean rides by hour and weekday, where the commute ridge is visible at a glance.
- The shape of the day, split into registered riders and casual riders.
- Mean rides per hour by reported weather condition.
- Every hour plotted against temperature, with a binned mean line.
- Month by month for both years, so growth and season sit in one chart.
- Four KPI cards that follow the filters: rides in view, mean per hour, busiest hour, share on
  annual memberships.

Controls: year, season, weather condition, day type and rider type. Every chart and card follows them.

## Data

| | |
|---|---|
| Source | UCI Machine Learning Repository, Bike Sharing Dataset |
| Page | https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset |
| Licence | CC BY 4.0 |
| Citation | Fanaee-T H, Gama J. Event labeling combining ensemble detectors and background knowledge. Progress in Artificial Intelligence (2013) |
| File | `hour.csv`, 17,379 rows, one per hour of 2011-2012 |
| Rides | Capital Bikeshare system data for Washington DC, aggregated by the dataset authors |
| Weather | Added by the dataset authors from freemeteo records |
| Snapshot | The UCI bundle as published (files dated 2013-12-20); downloaded by `src/fetch_data.py` |

Columns kept: date, year, month, hour, season, holiday, weekday, working day, weather condition,
temperature, humidity, wind speed, casual rides, registered rides, total rides. Temperature is
converted from the file's normalised value to Celsius (the dataset documents the multiplier of 41),
humidity to percent, wind to km/h.

## Method

1. `src/fetch_data.py` downloads the UCI bundle and unzips `hour.csv`.
2. `src/clean.py` converts the coded columns (season, weekday, weather) to readable labels, converts the
   normalised weather numbers to real units, and writes `data/hourly.csv` plus `data/summary.json`.
3. `src/build_dashboard.py` builds `dashboard/index.html` from that table.
4. `src/report_numbers.py` prints every figure quoted below, straight from the cleaned table.

The weather comparison is done at a matched stratum: for each combination of hour of day and day type
(working day or not), the mean rides in rain are divided by the mean rides in clear weather, and those
ratios are averaged weighted by the number of clear hours in each stratum. Comparing raw averages would
just measure that it rains more in winter and at night.

## What the numbers say

- 3,292,679 rides in two years: 2,672,662 on annual memberships (81.2%) and 620,017 casual (18.8%).
- Mean 189.5 rides per hour. The busiest hour of the day is 17:00, with a mean of 461.5 rides; on
  working days that hour averages 525.3. At the weekend the peak moves to 13:00 with 372.7.
- Casual and registered riders are two different clocks. Casual riders are 6.0% of the riders at 08:00,
  16.1% at 17:00 and 28.5% at 13:00.
- Growth: the mean hour went from 143.8 rides in 2011 to 234.7 in 2012, up 63.2%.
- Weather, at the same hour and day type: rain carries 0.54 of the clear-weather volume, a fall of
  46.4% across 48 strata. Mist and cloud cost 11.6% (0.88 of clear).
- Temperature: hours at 25 C or above average 268.7 rides, hours at 5 C or below average 48.6.

## What this does not show

- Two years, one city, one system that was growing fast. The 63% year-on-year rise is growth in the
  network, the fleet and the membership base as much as it is demand from the same people, so it is not
  a demand forecast.
- Weather is four coarse categories plus temperature, humidity and wind, taken from a single source. It
  cannot separate a drizzle from a downpour beyond the category, and only three hours in the whole file
  report heavy rain or snow.
- Counts are hourly aggregates for the whole system. There is no station, no origin-destination pair and
  no trip duration, so nothing here says where people ride.
- Holidays are a single flag from the dataset, so the "weekend or holiday" filter mixes two different
  kinds of day.
- No model is fitted. Everything on the page is an average of observed hours, which is deliberate: the
  comparison is meant to be readable, not predictive.

## Files

| Path | What it is |
|---|---|
| `src/fetch_data.py` | downloads and unzips the UCI bundle |
| `src/clean.py` | labelled, unit-converted table plus `data/summary.json` |
| `src/build_dashboard.py` | builds `dashboard/index.html` with plotly.js inlined |
| `src/report_numbers.py` | prints every number quoted in this README |
| `data/hourly.csv` | 17,379 hourly rows |
| `tests/test_dashboard.py` | 14 checks on the table, the weather comparison and the page |

## Reproduce

```
pip install -r requirements.txt
python src/fetch_data.py
python src/clean.py
python src/build_dashboard.py
python -m pytest -q tests
```

## Licence

The code in this repository is released under the MIT License; see `LICENSE`. The dataset is published
by UCI under CC BY 4.0 and is attributed above; it keeps its own terms and the MIT licence covers the
code only.
