# Methods and data dictionary

[Read the study](../README.md) · [Italian edition](it/README.md) · [Reproduction](reproduce.md)

## Scope and selection

Taza Research compared three SwissMetNet sites in Ticino with eight complete winters of hourly reporting. They represent a plain, a south-facing slope and a ridge in the same part of the canton. This is an exploratory, geographically selected comparison. The headline interval, the largest positive difference and the most contrasting hours were selected after inspecting the measurements. There is no claim of representativeness for Ticino or the Alps.

The first full winter begins in December 2018. [MeteoSwiss documents a different hourly timetable before 2018](https://opendatadocs.meteoswiss.ch/general/download). The last complete winter at the time of extraction ended in February 2026. All observations are air temperatures at 2 m above ground. The source is the [automatic ground station collection](https://data.geo.admin.ch/api/stac/v1/collections/ch.meteoschweiz.ogd-smn), with hourly parameter `tre200h0` and instantaneous parameter `tre200s0` for the separate spot check.

## Reference times

The archive labels an hourly mean by the end of the hour, in UTC. For the winter dates in this comparison local time is CET, UTC+1. We use local dates from 1 December through the last day of February. For each local calendar day the 24 end times run from 01:00 to 24:00 CET. These correspond to UTC labels 00:00 through 23:00 on the same date. Thus a row labelled `date_cet=2021-12-29, end_hour_cet=24` ends at 00:00 on 30 December CET. The timestamp columns in the runs table use ordinary ISO 8601 dates with a +01:00 offset.

For an example, the published hourly value labelled 08:00 UTC on 1 January 2022 covers six successive ten-minute measurements at 07:10, 07:20, 07:30, 07:40, 07:50 and 08:00 UTC. These become 08:10 through 09:00 in Ticino. The instantaneous series is used only for this one hour, selected after the hourly scan. Recomputing each mean with these six samples gives −0.4667, +12.5167 and +13.2167 °C respectively at MAG, OTL and CIM, or the published −0.5, +12.5 and +13.2 °C at one decimal place. These are spot samples. The hourly mean gives no guarantee about the temperature at every instant.

## Completeness, units and positions

The selected winters include the two leap days in 2020 and 2024. There are 722 dates × 24 hourly means × three sites = 51,984 source entries. Duplicates and missing values fail the build. No missing temperatures are replaced, and ties remain ties. The files retain the source UTC timestamps in [measurements.csv](../src/measurements.csv) and [spot.csv](../src/spot.csv), the two [parameter descriptions](../src/parameters.csv) and all three [station records](../src/stations.csv). We use the published station metadata in the dated snapshot. Distances use the haversine formula with mean radius 6,371.0088 km, rounded to 0.1 km. They are horizontal great-circle approximations, independent of the elevation difference.

The third station is a separate observation on a different slope. Its values give context and never enter the two-station ranking. We use measured station records as published, without corrections for urban development, historical exposure, relocations, wind or other local conditions. This sample is unsuitable for estimating a long-term temperature trend or a regional vertical lapse rate.

## Comparison rules

The difference is the published hourly mean at Cimetta minus that at Magadino / Cadenazzo. Calculations use integer tenths of a degree before formatting. Positive, zero and negative differences are classified as `cim`, `tie` and `mag`. Across all 17,328 matched hours the totals are 4,647, 95 and 12,586 respectively. The 13.7 °C peak is directional. The most negative difference is −14.9 °C.

A run starts with an hour that meets the threshold after a gap or a failing hour. It ends with the last adjacent qualifying observation, counting both endpoints. The minimum difference is inclusive. At the stated source precision, strictly greater than zero is equivalent to at least 0.1 °C. We also test thresholds of 1, 3 and 5 °C. A one-hour failure splits a sequence. Work in each winter stops at the winter boundary, even if a sequence could continue into March or have begun in November. The longest 112-hour run is bracketed on both sides by a negative reading. Threshold comparisons reuse the same underlying hours and should never be added to estimate distinct weather events.

At each end hour we count the dates when the ridge is warmer. We rank these 24 counts and select the maximum and minimum for a same-date cross-tabulation. The maximum is 304 at 08:00, the minimum 38 at 15:00. Those reports are not independent trials. The comparison is descriptive, with no significance test or forecast. The matrix counts each date exactly once. A morning lead followed by an afternoon lead says nothing about whether the lead persisted between the two observations.

## CSV guide

All derived files use UTF-8, decimal points, comma delimiters and a source field. Temperature columns ending in `_c` are degrees Celsius.

| File | Fields |
|:---|:---|
| [hours](../public/hours.csv) | `date_cet` assigns each hour to the day it completes. `winter` identifies its December year and following year. `end_hour_cet` is 1–24. `end_utc` is the original end time in ISO format. `mag_c`, `otl_c`, `cim_c` are hourly means. `cim_minus_mag_c` is the signed difference and `warmer` is the comparison result. |
| [days](../public/days.csv) | `08` and `15` specify end hours in the corresponding station, difference and winner fields. `hours_cim_warmer` counts all 24 comparisons favouring Cimetta. `max_cim_minus_mag_c` is the largest signed lead and `first_hour_at_maximum` is its earliest end hour. A negative maximum means the plain led in every hour. |
| [runs](../public/runs.csv) | `lower_bound_c` is inclusive. `hours` counts qualifying hourly means. `first_end_cet` and `last_end_cet` are inclusive end labels. `min_gap_c` and `max_gap_c` describe the run. `first_max_end_cet` reports the earliest peak. Sorted within each threshold by duration, then first timestamp. |
| [clock](../public/clock.csv) | For each hour, the three winner counts sum to `dates`. Threshold tests are inclusive. `mag_below_zero_cim_above_zero` requires opposite signs, excluding zero. `mag_below_otl_below_cim` requires three strictly increasing means. The median can fall between two tenths. `dates_at_maximum` counts dates at the largest signed difference. |
| [spot](../public/spot.csv) | Six instantaneous triples with UTC timestamp, local clock time and signed gap. These six rows are limited to the hour of the largest positive hourly gap. |
| [pairs](pairs.csv) | Each ordered pair of end hours includes winner totals and nine mutually exclusive cells. For example, `cim_then_mag` counts dates favouring Cimetta at the first selected hour and Magadino at the second. The two hours may be identical or supplied in reverse chronological order. |
| [months](months.csv) and [winters](winters.csv) | The same comparison matrix for 08:00 and 15:00 by calendar month across winters or by full winter. |
| [distances](distances.csv) | Station codes, horizontal distance in km and elevation of the second station minus the first in metres. |

## Data rights

Source: MeteoSwiss · SwissMetNet. Station data and original Taza Research tables, artwork and text are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [NOTICE.md](../NOTICE.md).
