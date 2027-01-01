#!/usr/bin/env python3
"""Search Openverse for sound effects and download them with their credits. Standard library only."""
import argparse, csv, json, re, urllib.error, urllib.parse, urllib.request
from pathlib import Path

API = "https://api.openverse.org/v1/audio/"
UA = {"User-Agent": "openverse-sfx-skill/1.0"}


def fetch(url):
    try:
        return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
    except urllib.error.HTTPError as e:
        if e.code != 429:
            raise
        hours = int(e.headers.get("Retry-After", 0)) / 3600
        raise SystemExit(f"Openverse limit reached (10 searches a day per IP without a key): free again in {hours:.1f} h")


def search(a):
    q = {"q": a.query, "source": "freesound", "page_size": 20,
         "license": "cc0,pdm,by" if a.license == "by" else "cc0,pdm"}
    rows = json.loads(fetch(API + "?" + urllib.parse.urlencode(q)))["results"]
    return [r for r in rows if (r["duration"] or 0) <= a.max_dur * 1000][:a.n]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["search", "get"])
    p.add_argument("query")
    p.add_argument("--n", type=int, default=8)
    p.add_argument("--max-dur", type=float, default=10, help="seconds")
    p.add_argument("--license", choices=["cc0", "by"], default="cc0")
    p.add_argument("--out", default="sfx")
    a = p.parse_args()
    rows = search(a)
    if not rows:
        raise SystemExit("nothing found: try other words or a longer --max-dur")
    for r in rows:
        tags = ", ".join(t["name"] for t in (r["tags"] or [])[:6])
        print(f'{(r["duration"] or 0) / 1000:5.1f}s  {r["license"]:4} {r["title"]}  [{tags}]  {r["foreign_landing_url"]}')
    if a.cmd == "search":
        return
    out = Path(a.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    log = out / "credits.csv"
    new = not log.exists()
    with log.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["file", "title", "author", "license", "page", "credit"])
        for r in rows:
            slug = re.sub(r"\W+", "-", r["title"].lower()).strip("-")[:50]
            name = f'{slug}-{r["id"][:8]}.mp3'
            (out / name).write_bytes(fetch(r["url"]))
            w.writerow([name, r["title"], r["creator"], r["license"], r["foreign_landing_url"], r["attribution"]])
            print("saved", out / name)


if __name__ == "__main__":
    main()
