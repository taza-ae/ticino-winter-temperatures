# Reproducing the winter comparison

All working paths below are relative to the repository root. Python 3.9 or later with the standard library suffices for all calculations and both HTML files. No downloads are needed to verify the published results. Keep Python assertions enabled.

## 1. Verify and build

```sh
python3 check.py
python3 figure.py
python3 build.py
python3 check.py
```

`analysis.py` verifies the five source files against [INPUTS.sha256](../INPUTS.sha256). It matches measurements by station and exact UTC timestamp with rejection of missing or duplicate observations. It works in integer tenths. `figure.py` writes the six SVG files. `build.py` writes the tables, English and Italian HTML, chart metadata and story record. It embeds the temperatures and scripts in the HTML. The two views need no server-side computation or third-party code on the page.

`check.py` does not import the analysis module. It starts with decimal source values, constructs an independent hourly calendar, checks every paired value and uses the offset between timestamp and row index to reconstruct all runs. It compares all 576 ordered hour pairs and checks the season tables, spot check, SVGs, PNG dimensions and local links.

## 2. Optional raster export and browser tests

The PNGs are included. To regenerate them, install Playwright for Node.js and Chromium in a separate local environment. The scripts accept `BROWSER_BIN` as an optional path to an installed Chromium-based browser. The included editions used Google Chrome with Helvetica Neue and Arial fallbacks.

```sh
node render.cjs
node qa.cjs
```

The renderer checks text boundaries and collisions before writing the posters. Different browsers or fonts can change raster pixels. The browser tests route requests to local files with network access disabled. The cases cover both languages with scripts enabled and disabled, 19 viewport widths, all 576 ordered hour pairs, 36 winter and threshold options per language, download row counts and state transfer between pages.

Open `public/index.html` or `public/it/index.html` in a browser. The site’s publication pipeline adds archive references and source-feed links to the live HTML after release. This archived copy contains the complete calculations and graphics independently.

## 3. Optional source refresh

The source extract in [src](../src) is the reproducible edition. The original files are maintained by MeteoSwiss. They can be revised, and the current year moves from the recent file into historical archives after annual updates.

```sh
python3 extract.py --output verification-snapshot
```

The script retrieves 14 CSV resources listed in [sources.json](../src/sources.json). It reads only small windows of the three ten-minute files and confirms that every expected timestamp is present. It will stop if the files grow beyond the request limits or the selected records differ from the frozen version. No credentials are required. Avoid repeated downloads. [Provider conditions](https://opendatadocs.meteoswiss.ch/general/terms-of-use) apply.

To use an existing directory of the original files, put all 14 CSV files there under their original basenames and use the following command.

```sh
python3 extract.py --local original-files --output verification-local
```

A new, empty destination is required. Refreshes cannot overwrite the source extract in place. Treat any changed measurement or parameter description as a new edition requiring review. To validate release bytes before local edits, use `shasum -a 256 -c SHA256SUMS` on macOS or `sha256sum -c SHA256SUMS` on Linux.
