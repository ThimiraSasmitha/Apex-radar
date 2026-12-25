"""Apex Radar: pull patch notes, score balance pressure, guess the next patch."""
import argparse, csv, html, json, re, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent
CFG = json.loads((ROOT / "config.json").read_text())
STORE = ROOT / "data" / "posts.json"
API = "https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?"
DAY = 86400