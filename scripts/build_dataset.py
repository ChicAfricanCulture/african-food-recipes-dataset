#!/usr/bin/env python3
"""Build the African Food Recipes dataset from the blog's public feed.

Usage:
    pip install beautifulsoup4
    python scripts/build_dataset.py                     # read the live feed
    python scripts/build_dataset.py --from-file x.json  # rebuild from a saved copy of the posts

Only published posts are in the feed, so scheduled posts and drafts are never included.
"""
import argparse, csv, hashlib, json, re, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from bs4 import BeautifulSoup

FEED = "https://www.africanfood.recipes/feeds/posts/default?alt=json&max-results=150&start-index={}"
DATA = Path(__file__).resolve().parent.parent / "data"
SERIES = ["Fruits of Africa", "Staples and Swallows", "Greens and Wild Edibles", "Regional Kitchens"]
SENSES = ["Sight", "Smell", "Taste", "Touch", "Sound"]


def text(node):
    t = re.sub(r"\s+", " ", node.get_text(" ")).strip()
    return re.sub(r"\s+([.,;:!?)\]”’])", r"\1", re.sub(r"([(\[“])\s+", r"\1", t))


def fetch():
    posts, start = [], 1
    while True:
        req = urllib.request.Request(FEED.format(start), headers={"User-Agent": "AfricanFoodRecipesDataset/1.0"})
        feed = json.load(urllib.request.urlopen(req, timeout=60))["feed"]
        entries = feed.get("entry", [])
        for e in entries:
            posts.append({
                "id": e["id"]["$t"], "published": e["published"]["$t"], "updated": e["updated"]["$t"],
                "title": e["title"]["$t"], "labels": [c["term"] for c in e.get("category", [])],
                "author": e["author"][0]["name"]["$t"],
                "url": next(l["href"] for l in e["link"] if l["rel"] == "alternate"),
                "content": e["content"]["$t"]})
        total = int(feed["openSearch$totalResults"]["$t"])
        if len(posts) >= total or not entries:
            break
        start += len(entries)
    if not posts or len(posts) != total:
        sys.exit(f"Feed says {total} posts but {len(posts)} were read. Nothing was changed.")
    return posts


def table_rows(table):
    return [[c for c in r.find_all(["th", "td"])] for r in table.find_all("tr")]


def sources_of(soup):
    head = next((h for h in soup.find_all(["h2", "h3"])
                 if re.match(r"(sources|references|further reading)", text(h), re.I)), None)
    if not head:
        return []
    items = []
    for n in head.find_all_next(["h2", "li"]):
        if n.name == "h2":
            break
        if not n.find("li"):
            items.append(n)
    return items


def build(raw):
    posts, senses, sources, swallows = [], [], [], []
    for p in sorted(raw, key=lambda x: x["published"], reverse=True):
        pid = p["id"].rsplit("post-", 1)[-1]
        url = p["url"].replace("http://", "https://")
        soup = BeautifulSoup(p["content"], "html.parser")
        ld = " ".join(s.get_text() for s in soup.find_all("script", type="application/ld+json"))
        for x in soup(["script", "style"]):
            x.decompose()
        base = {"post_id": pid, "food": p["title"], "url": url}
        n_sense = 0
        for t in soup.find_all("table"):
            rows = table_rows(t)
            head = [text(c) for c in rows[0]] if rows else []
            if head[:1] == ["Sense"]:
                for r in rows[1:]:
                    cells = [text(c) for c in r] + [""] * 4
                    name, _, detail = cells[0].partition(",")
                    # A cell that opens with the phrase is a gap, even if a note about the gap follows it.
                    gap = re.search(r"not recorded yet", cells[1], re.I)
                    senses.append({**base, "sense": name.strip(), "sense_detail": detail.strip(),
                                   "status": "recorded" if not gap else "not recorded yet" if gap.start() == 0 else "partly recorded",
                                   "what_to_notice": cells[1], "what_it_tells_you": cells[2], "who_noticed": cells[3]})
                    n_sense += 1
            elif head[:2] == ["Dish", "Made from"]:
                for r in rows[1:]:
                    c = [text(x) for x in r] + [""] * 5
                    swallows.append({"dish": c[0], "made_from": c[1], "how_it_feels_and_tastes": c[2],
                                     "swallow_or_chew": c[3], "who_noticed": c[4], "url": url})
        items = sources_of(soup)
        for i, li in enumerate(items, 1):
            links = [a["href"] for a in li.find_all("a", href=True) if a["href"].startswith("http")]
            t = text(li)
            sources.append({**base, "source_number": i, "source_text": t, "source_urls": " | ".join(links),
                            "archived_copy": "yes" if any("web.archive.org" in u for u in links) else "no",
                            "page_offline": "yes" if "no longer online" in t else "no"})
        for b in soup.find_all(["p", "li", "h1", "h2", "h3", "h4", "tr", "figcaption", "div"]):
            b.append("\n")
        plain = "\n".join(l for l in (re.sub(r"[ \t\xa0]+", " ", x).strip() for x in soup.get_text().split("\n")) if l)
        posts.append({**base, "published": p["published"], "updated": p["updated"], "author": p["author"],
                      "series": "; ".join(s for s in SERIES if s in p["labels"]),
                      "labels": "; ".join(p["labels"]),
                      "has_recipe": "yes" if re.search(r'"@type"\s*:\s*"Recipe"', ld) else "no",
                      "sense_rows": n_sense, "source_count": len(items), "word_count": len(re.findall(r"\w+(?:['’]\w+)*", plain)),
                      "plain_text": plain, "content_sha256": hashlib.sha256(p["content"].encode()).hexdigest(),
                      "html": p["content"]})
    return posts, senses, sources, swallows


def write_csv(name, rows, drop=()):
    cols = [c for c in rows[0] if c not in drop]
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from-file", help="saved JSON list of posts, instead of the live feed")
    a = ap.parse_args()
    raw = json.load(open(a.from_file, encoding="utf-8")) if a.from_file else fetch()
    posts, senses, sources, swallows = build(raw)
    DATA.mkdir(exist_ok=True)
    old = DATA / "posts.json"
    before = {p["post_id"]: p["content_sha256"] for p in json.load(open(old, encoding="utf-8"))} if old.exists() else {}
    now = {p["post_id"]: p["content_sha256"] for p in posts}
    if before == now:
        print("No posts changed.")
        return
    write_csv("posts.csv", posts, drop=("html",))
    write_csv("senses.csv", senses)
    write_csv("sources.csv", sources)
    if swallows:
        write_csv("swallow_dishes.csv", swallows)
    json.dump(posts, open(old, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    summary = {"built_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "posts": len(posts), "sense_rows": len(senses),
               "sense_rows_not_recorded": sum(s["status"] == "not recorded yet" for s in senses),
               "sense_rows_partly_recorded": sum(s["status"] == "partly recorded" for s in senses),
               "sources": len(sources), "swallow_dishes": len(swallows),
               "new_posts": [i for i in now if i not in before], "removed_posts": [i for i in before if i not in now],
               "changed_posts": [i for i in now if i in before and before[i] != now[i]]}
    json.dump(summary, open(DATA / "summary.json", "w"), indent=1)
    print(json.dumps({k: v if not isinstance(v, list) else len(v) for k, v in summary.items()}))


if __name__ == "__main__":
    main()
