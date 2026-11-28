#!/usr/bin/env python3
"""LOCATOR ONLY: find shamela entry-page candidates for the Al-Kafi 558 chain
narrators in Taqrib (8609) / Tahdhib al-Tahdhib (1293). Prints snippets for
manual anchor planning; fetches nothing into the repo."""
import re
import sys
import time
import urllib.parse
import urllib.request

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")

QUERIES = [
    # --- Taqrib (shamela 8609): Abu Ayyub al-Khazzaz + Abu Basir al-Muradi candidate
    ("taqrib_abu_ayyub_kunya", 8609, "أبو أيوب"),
    ("taqrib_yahya_uthman_said", 8609, "يحيى بن عثمان"),
    # --- Tahdhib al-Tahdhib (shamela 1293)
    ("tahdhib_khazzaz", 1293, "الخزاز"),
    # --- Tahdhib al-Kamal (shamela 3722)
    ("kamal_khazzaz", 3722, "الخزاز"),
    ("kamal_ibrahim_ibn_hashim", 3722, "إبراهيم بن هاشم"),
    ("kamal_ali_ibn_ibrahim", 3722, "علي بن إبراهيم"),
]


def post_search(book: int, term: str) -> str:
    data = urllib.parse.urlencode({"term": term, "books[]": str(book)}).encode()
    req = urllib.request.Request(
        "https://shamela.ws/ajax/search", data=data, headers={
            "User-Agent": UA, "X-Requested-With": "XMLHttpRequest",
            "Content-Type": "application/x-www-form-urlencoded"})
    for _ in (1, 2):
        try:
            return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
        except Exception as e:
            print(f"  retry ({e})", file=sys.stderr)
            time.sleep(2)
    raise RuntimeError("search failed twice")


def main():
    for name, book, term in QUERIES:
        html = post_search(book, term)
        arts = re.findall(r'<article class="srch-result">(.*?)</article>', html, re.S)
        print(f"\n### {name} | book {book} | term {term!r} | {len(arts)} hits")
        for a in arts[:4]:
            link = re.search(r'href="https://shamela\.ws/book/(\d+)/(\d+)"', a)
            # strip tags for a readable snippet
            txt = re.sub(r"<[^>]+>", " ", a)
            txt = re.sub(r"\s+", " ", txt).strip()
            pg = f"/book/{link.group(1)}/{link.group(2)}" if link else "??"
            print(f"  [{pg}] {txt[:220]}")


if __name__ == "__main__":
    main()
