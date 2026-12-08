#!/usr/bin/env python3
"""Publishes Pip's Good Morning images, each from the day before its date.

The page shows an image only from its date on the viewer's phone; publishing a
day early means it is already there at midnight, before the morning run.

day-01 is 1 January 2027, day-365 is 31 December 2027. Writes <out>/pip/<date>.jpg
and <out>/pip.json. Safe to run any number of times.
Usage: python3 -I build_pip.py [--out DIR] [--today YYYY-MM-DD]
"""
import argparse, datetime as dt, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# The Mac first, then the LaCie drive (the folder there is " Gallery", with a space).
SOURCES = [os.path.join(os.path.expanduser("~"), "🌅 Gallery", "Good Morning"),
           "/Volumes/LaCieData/ Gallery/Good Morning"]
SRC = next((d for d in SOURCES if os.path.isdir(d)), None)
START = dt.date(2027, 1, 1)

def sources():
    found = {}
    for f in os.listdir(SRC) if SRC else []:
        m = re.match(r"^day-(\d+)-.*\.png$", f)
        if m:
            n = int(m.group(1))
            if n in found:
                sys.exit(f"ERROR two Pip images for day {n}: {found[n]} and {f}")
            found[n] = f
    return found

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "site"))
    ap.add_argument("--today", default=dt.date.today().isoformat())
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today)
    img = os.path.join(a.out, "pip")
    os.makedirs(img, exist_ok=True)
    found, live, missing = sources(), [], []
    for n in range(1, 366):
        date = START + dt.timedelta(n - 1)
        if date > today + dt.timedelta(1):
            break
        if n not in found:
            # Keep a day already published if its source is not reachable.
            if os.path.exists(os.path.join(img, f"{date}.jpg")):
                live.append(date.isoformat())
                continue
            missing.append(n)
            continue
        src, dst = os.path.join(SRC, found[n]), os.path.join(img, f"{date}.jpg")
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "80", "-Z", "900",
                            src, "--out", dst], check=True, capture_output=True)
            print(f"ADDED Pip {date} (day {n})")
        live.append(date.isoformat())
    with open(os.path.join(a.out, "pip.json"), "w") as fh:
        json.dump(live, fh, separators=(",", ":"))
    print(f"Pip: {len(live)} images live")
    if missing:
        sys.exit(f"ERROR no Pip image for day(s) {missing}")

if __name__ == "__main__":
    main()
