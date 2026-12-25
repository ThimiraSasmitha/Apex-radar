"""Apex Radar: pull patch notes, score balance pressure, guess the next patch."""
import argparse, csv, html, json, re, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent
CFG = json.loads((ROOT / "config.json").read_text())
STORE = ROOT / "data" / "posts.json"
API = "https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?"
DAY = 86400

def fetch(known):
    """Page back through Steam news; stop once a page holds nothing new."""
    end = None
    for _ in range(30):
        q = {"appid": 1172470, "count": 100, "maxlength": 0, "feeds": "steam_community_announcements"}
        if end: q["enddate"] = end
        with urllib.request.urlopen(API + urllib.parse.urlencode(q), timeout=30) as r:
            items = json.load(r)["appnews"]["newsitems"]
        new = [i for i in items if i["gid"] not in known]
        # refresh recent posts too, since notes get edited after release
        for i in items:
            known[i["gid"]] = {k: i[k] for k in ("gid", "title", "date", "url", "contents")}
        if not new or len(items) < 2: break
        end = items[-1]["date"] - 1
        time.sleep(1)
    return known

def lines(text):
    text = re.sub(r"\[/?(p|h\d|list|olist)[^\]]*\]|\[\*\]|<br\s*/?>|</(p|li|h\d)>", "\n", text)
    text = re.sub(r"\[[^\]]*\]|<[^>]+>|\{STEAM[^}]*\}\S*", "", text)
    return [l.strip(" -*•\t") for l in html.unescape(text).split("\n") if l.strip(" -*•\t")]

def found(line):
    return [n for n in CFG["legends"] + CFG["weapons"]
            if re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", line, re.I if n not in ("Ash", "Volt", "Alter", "Fuse") else 0)]

LOWER_IS_GOOD = r"cooldown|reload|recoil|delay|charge time|wind.?up|cost|spread|deploy time|cast time|draw time"

def direction(line):
    """+1 buff, -1 nerf, 0 unknown. A heuristic, not real comprehension."""
    l = line.lower()
    if re.match(r"fixed|fix:", l): return 0
    if re.search(r"\bbuff", l): return 1
    if re.search(r"\bnerf", l): return -1
    up = bool(re.search(r"increas|raised|faster|longer|\bmore\b|added|now can|can now", l))
    down = bool(re.search(r"reduc|decreas|lower|slower|shorter|fewer|removed|no longer", l))
    nums = re.search(r"(\d+\.?\d*)\D{0,12}?(?:to|->|→|>>)\s*(\d+\.?\d*)", l)
    if nums and not (up or down):
        a, b = map(float, nums.groups())
        up, down = b > a, b < a
    if up == down: return 0
    d = 1 if up else -1
    if re.search(r"slower", l): return -1
    if re.search(r"faster", l): return 1
    return -d if re.search(LOWER_IS_GOOD, l) else d

def changes(posts):
    out = []
    for p in posts:
        if not re.search(r"patch|update|notes", p["title"], re.I): continue
        current = []
        for line in lines(p["contents"]):
            names = found(line)
            heading = len(line) < 40 and (not line.endswith(".") or line in names)
            if heading and names: current = names; continue
            if heading and re.search(r"weapons|legends|maps?$|modes|ranked|bug|fix|quality|store|audio|loot", line, re.I):
                current = []; continue
            d = direction(line)
            if d:
                for n in names or current:
                    out.append({"name": n, "dir": d, "date": p["date"], "line": line, "url": p["url"], "post": p["gid"]})
    return out

def usage(now):
    rows = {}
    path = ROOT / "meta.csv"
    if path.exists():
        for r in csv.DictReader(path.open()):
            t = datetime.fromisoformat(r["date"]).replace(tzinfo=timezone.utc).timestamp()
            if t <= now and now - t < 45 * DAY and t >= rows.get(r["name"], (0, 0))[0]:
                rows[r["name"]] = (t, float(r["usage_percent"]))
    return {k: v[1] for k, v in rows.items()}

