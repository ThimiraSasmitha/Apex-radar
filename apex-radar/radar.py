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

