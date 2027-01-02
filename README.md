# 112 hourly averages, all warmer on the ridge

**Taza Research · Ticino, Switzerland · Eight winters · 29 December 2026**

[Explore the hours](https://taza.ae/research/satellite/ticino-winter-temperatures/) · [Leggi in italiano](docs/it/README.md) · [Charts and credits](docs/press.md) · [Download the data](#the-tables) · [Reproduce the results](docs/reproduce.md)

For one hour early on New Year’s Day 2022 the station on the Ticino plain averaged **−0.5 °C**. On a ridge 1,458 metres higher the average was **+13.2 °C**. That 13.7 °C difference was the largest lead for Cimetta in the 17,328 winter hours we checked.

It was also part of an unusually long sequence. The ridge recorded a higher hourly mean than Magadino / Cadenazzo **112 times in a row**. We found 388 separate runs with a warmer ridge in eight winters. Only one passed the hundred-hour mark.

![The hourly mean at Cimetta exceeded Magadino in 112 consecutive comparisons over New Year 2022. The peak gap was 13.7 °C.](public/main.png)

[Main chart in PNG](public/main.png) · [SVG](public/main.svg) · [Italian edition](public/it/main.png) · [Hour-by-hour table](public/hours.csv)

## Where the run began and ended

The first comparison to favour Cimetta was the hour ending at midnight between 29 and 30 December. Both the hour before the run and the one after it favoured the plain by exactly 0.4 °C.

| End of hour, local time | Magadino / Cadenazzo | Locarno / Monti | Cimetta | Ridge minus plain |
|:---|---:|---:|---:|---:|
| 29 Dec 2021, 23:00 | 8.2 | 10.3 | 7.8 | −0.4 °C |
| 30 Dec 2021, 00:00 | 6.3 | 9.8 | 8.2 | +1.9 °C |
| 1 Jan 2022, 09:00 | −0.5 | 12.5 | 13.2 | +13.7 °C |
| 3 Jan 2022, 15:00 | 7.5 | 8.1 | 7.9 | +0.4 °C |
| 3 Jan 2022, 16:00 | 6.6 | 8.3 | 6.2 | −0.4 °C |

All values are hourly mean air temperatures at 2 metres above ground, in °C. Times are CET (UTC+1). Each label marks the end of the measurement hour. The first six samples of the sequence fall between 23:10 on 29 December and 00:00 on 30 December.

## A stricter test changes which winter comes first

At a minimum gap of 1 °C, the New Year run splits into shorter pieces. Its longest surviving piece contains 86 consecutive averages. The lead moves to December 2023.

| Minimum advantage for Cimetta | Runs | Longest | First end time, CET | Last end time, CET |
|:---|---:|---:|:---|:---|
| Any positive gap | 388 | 112 h | 30 Dec 2021, 00:00 | 3 Jan 2022, 15:00 |
| At least 1 °C | 349 | 91 h | 16 Dec 2023, 17:00 | 20 Dec 2023, 11:00 |
| At least 3 °C | 245 | 84 h | 30 Dec 2021, 01:00 | 2 Jan 2022, 12:00 |
| At least 5 °C | 189 | 22 h | 13 Dec 2021, 17:00 | 14 Dec 2021, 14:00 |

[Inspect all four cutoffs](https://taza.ae/research/satellite/ticino-winter-temperatures/?thresh=10#runs) · [Run lengths and extrema](public/runs.csv)

## A thermometer reading is different from an hourly mean

The hour labelled 09:00 on 1 January included six observations, ten minutes apart. Five of the six at Magadino were below zero. At precisely 09:00, the thermometer read **+0.3 °C**. Across the two stations the instantaneous difference then was 14.1 °C. Averaging the six readings separately at each station reproduces the published hourly means to one decimal place.

![Six ten-minute readings at Magadino. The 09:00 reading was positive, while the hourly mean was negative.](public/spot.png)

[The 18 readings in six rows](public/spot.csv) · [Italian version](public/it/spot.png) · [Vector graphic](public/spot.svg)

## The hours when the ridge most often had the lead

We counted the dates with a higher hourly mean at Cimetta for each of the 24 end times. The high point was 08:00, when Cimetta led on 304 of 722 dates. The low point was 15:00, with 38. All 38 were also among the 304 morning leads. On 265 of the other morning leads, the plain was warmer in the afternoon. On 15 December 2021 both stations averaged exactly 7.5 °C in the hour ending at 15:00.

| Warmer site at 08:00 ↓ and 15:00 → | Cimetta | Equal | Magadino | Dates |
|:---|---:|---:|---:|---:|
| Cimetta | 38 | 1 | 265 | 304 |
| Equal | 0 | 0 | 6 | 6 |
| Magadino | 0 | 0 | 412 | 412 |
| **Total** | **38** | **1** | **683** | **722** |

The highlighted hours are the extremes selected after looking at all 24. At 07:00 the count was 303. At 09:00 it was 299. At 14:00 and 16:00 it was 46 and 60 respectively. All 576 ordered hour pairs are available, including comparisons of an hour with itself.

![Number of dates with the warmer hourly mean on the ridge for every hour, followed by December, January and February counts.](public/clock.png)

In February the plain led on **all 226 dates at 15:00**. Changing that single time to 14:00 gives 222 leads for Magadino, three for Cimetta and one tie. [Try the February comparison](https://taza.ae/research/satellite/ticino-winter-temperatures/?period=m02&first=8&second=14#compare).

## What the stations tell us

| SwissMetNet | Elevation | Setting | Role |
|:---|---:|:---|:---|
| MAG · Magadino / Cadenazzo | 203 m | Plain | Reference temperature |
| OTL · Locarno / Monti | 367 m | South-facing slope | Independent location for context |
| CIM · Cimetta | 1,661 m | Ridge | Comparison temperature |

A cold pool over the plain can coexist with milder air above it. [MeteoSwiss describes this winter mechanism](https://www.meteosvizzera.admin.ch/dam/jcr%3Ad951c86e-34d3-46a1-acb7-b1e172e56d4f/alpenbulletin_winter-2026_IT_20260527_HighRes.pdf#page=10). The plain and ridge stations are 11.8 km apart horizontally. The slope station is 11.3 km from the plain and 3.2 km from Cimetta. These observations cannot establish a vertical temperature profile at a single location, a cause, fog, a trend or which station was warmer at every instant.

The largest lead for the plain was **14.9 °C** on 3 February 2020 in the hour ending at 16:00 CET. The 13.7 °C headline refers specifically to the largest lead for the ridge. Both comparisons are limited to the eight winters sampled.

## The tables

| File | Rows | One row per |
|:---|---:|:---|
| [hours.csv](public/hours.csv) | 17,328 | Winter hour with all three means, UTC end, local date and difference |
| [days.csv](public/days.csv) | 722 | Local date with the 08:00 and 15:00 comparison, daily peak and count |
| [runs.csv](public/runs.csv) | 1,171 | Consecutive sequence for one of four thresholds |
| [clock.csv](public/clock.csv) | 24 | End hour across all dates |
| [spot.csv](public/spot.csv) | 6 | Ten-minute timestamp during the peak hour |
| [pairs.csv](docs/pairs.csv) | 576 | Ordered pair of end hours and its full comparison matrix |
| [winters.csv](docs/winters.csv) · [months.csv](docs/months.csv) | 8 and 3 | Winter or calendar month at 08:00 and 15:00 |
| [distances.csv](docs/distances.csv) | 3 | Pair of station locations |

[Definitions and checks](docs/method.md) · [Original source links](src/sources.json) · [Source extracts](src/measurements.csv) · [Usage and credit](NOTICE.md)

### Example with Python

```python
import csv
from decimal import Decimal

with open("public/hours.csv", encoding="utf8") as file:
    rows = list(csv.DictReader(file))

peak = max(rows, key=lambda r: Decimal(r["cim_minus_mag_c"]))
print(peak["end_utc"], peak["cim_minus_mag_c"])
print(sum(r["warmer"] == "cim" for r in rows if r["end_hour_cet"] == "8"))
```

Expected values are `2022-01-01T08:00Z`, `13.7` and `304`. Run `python3 build.py` and `python3 check.py` to reconstruct the analysis from the included source observations.

## Reuse

**[Taza Research (taza.ae)](https://taza.ae/) · [Ticino winter temperatures](https://taza.ae/research/satellite/ticino-winter-temperatures/) · Source: MeteoSwiss · SwissMetNet · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**

You may reuse the tables, charts and text with credit, a link to the licence and an indication of any changes. Code is released under MIT. See [LICENSE](LICENSE), [source notes](NOTICE.md) and [citation metadata](CITATION.cff).
