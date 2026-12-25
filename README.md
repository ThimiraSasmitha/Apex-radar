# Apex Radar
Run: `python radar.py` (Python 3.9+, no installs), then open `report.html`.

**Add usage data (matters most):** add rows to `meta.csv` with pick or loadout rates from a tracker site.
Rows older than 45 days are ignored.

**New legend or weapon:** add it to `config.json`.

**Missing notes:** if a Steam post only links to ea.com, save the text as `notes/YYYY-MM-DD.txt`.

**Limits:** buff/nerf detection is keyword-based and will misread some lines. These are guesses, not leaks.
Check the backtest figure before trusting them. Every git commit keeps the old predictions, so you can
compare them with the real patch.
