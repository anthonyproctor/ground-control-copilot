# Fetch current orbit data (TLEs) from CelesTrak, with a saved copy.

import sys
import time
from pathlib import Path

import httpx

# CelesTrak's orbit data service
URL = "https://celestrak.org/NORAD/elements/gp.php"

# saved copies live in a "cache" folder next to this file, no matter where it's run from
CACHE_DIR = Path(__file__).parent / "cache"
MAX_AGE_HOURS = 2


def fetch_tle(catnr):
    # catnr = satellite catalog number (25544 is the ISS)
    response = httpx.get(URL, params={"CATNR": catnr, "FORMAT": "tle"}, timeout=20)
    # stop with a clear error if CelesTrak says no (404, blocked, etc.)
    response.raise_for_status()
    return response.text


def get_tle(catnr):
    CACHE_DIR.mkdir(exist_ok=True)           # make the cache folder if it's missing
    cache_file = CACHE_DIR / f"{catnr}.tle"  # e.g. cache/25544.tle

    if cache_file.exists():
        # how many hours since the saved copy was written
        age_hours = (time.time() - cache_file.stat().st_mtime) / 3600
        if age_hours < MAX_AGE_HOURS:
            # status notes go to stderr so they never mix with real output
            print("(from cache)", file=sys.stderr)
            return cache_file.read_text()

    print("(fresh from CelesTrak)", file=sys.stderr)
    tle = fetch_tle(catnr)
    cache_file.write_text(tle)               # save a copy for next time
    return tle


# only runs when you do `uv run orbit.py`, not when another file imports this
if __name__ == "__main__":
    print(get_tle(25544))