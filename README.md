# Apex Radar

Guesses which Apex Legends weapons and legends will be buffed or nerfed next, using official patch posts from Steam.

This is a fan project. It is not affiliated with or endorsed by EA or Respawn.

## What it does

- Fetches Apex Legends announcements from the Steam news feed
- Reads buff and nerf lines using keyword rules
- Ranks the next likely changes and shows the patch lines behind each one
- Flags possible clashes between groups such as movement and area denial
- Backtests its rule against earlier updates
- Updates every 6 hours with GitHub Actions

## Run it

You need Python 3.9 or newer. There is nothing else to install.

```bash
python radar.py            # fetch new posts, then rebuild the report
python radar.py --offline  # rebuild from saved data
```

Open `report.html` to see the results. The same calls are saved in `predictions.json`.

## How the guesses work

Recent changes count more than old ones (60-day half-life). The tool expects the trend to continue: recently nerfed items are called for another nerf, and recently buffed items for another buff.

Usage data can override that. High usage pushes a call towards nerf, and low usage towards buff.

## Accuracy

In a first test on 25 December 2026, the direction was right for 56 of 83 changes (67%) across the history, and 26 of 36 (72%) over the last 20 update dates.

Read those numbers with caution:

- The rule was chosen after seeing this history, so the scores are likely optimistic.
- They only measure direction on items that did change, not whether the tool picks which items will change.
- Keyword reading can misjudge lines, especially in reworks.

A better test is comparing predictions saved before a patch with what the patch actually changes. The `pre-midseason` tag holds the calls made before the January 2027 mid-season update.

## Add usage data

Add rows to `meta.csv`:

```csv
date,name,usage_percent,source
2026-12-22,C.A.R.,20.8,exitlag.com/blog/apex-meta (share of loadouts)
```

Use names exactly as written in `config.json`. Rows older than 45 days are ignored.

## Customise

- New legends, weapons and clash groups go in `config.json`.
- If a Steam post only links to the full notes, save the text as `notes/YYYY-MM-DD.txt`. For automatic runs, also commit that file.

## Note on automatic updates

The workflow commits new data to the repository, so run `git pull` before editing locally.