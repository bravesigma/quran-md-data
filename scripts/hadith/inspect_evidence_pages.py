#!/usr/bin/env python3
"""Inspect candidate evidence pages before cutting entry slices.
Fetches pages, prints normalized main text; stores nothing."""
import re
import sys
import urllib.request

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")
JUNK = re.compile(r"[\u200c\u200e\u200f\u202a-\u202e\ufeff\u0640]")

PAGES = [
    ("taqrib", 8609, 545),   # Abu Ayyub kunya section
    ("taqrib", 8609, 519),   # Yahya b. Abd Allah [sawabuh Yahya b. Uthman]
    ("taqrib", 8609, 547),   # Abu Basir kunya entries
    ("taqrib", 8609, 324),   # Ali b. Ibrahim al-Wasiti
    ("tahdhib", 1293, 1472), # Ali b. Ibrahim (Wasiti) entry
    ("tahdhib", 1293, 2698), # kunya/name index: al-Khazzaz
    ("tahdhib", 1293, 2556), # kunya index: Abu Basir region?
]


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for _ in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read().decode("utf-8", "replace")
        except Exception as e:
            print(f"  retrying ({e})", file=sys.stderr)
    raise RuntimeError(f"fetch failed twice: {url}")


def shamela_main(html: str) -> str:
    parts = []
    for b in re.findall(r"<p>(.*?)</p>", html, re.S):
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b)).strip()
        if not t:
            continue
        if any(k in t for k in ("يبحث الموقع", "لا يُشترط", "النتائج", "المكتبة الشاملة")):
            continue
        parts.append(JUNK.sub(" ", t))
    return re.sub(r"\s+", " ", " ".join(parts))


for host, book, page in PAGES:
    url = f"https://shamela.ws/book/{book}/{page}"
    txt = shamela_main(fetch(url))
    print(f"\n\n########## {host} book {book} page {page} ##########")
    print(txt[:2600])
    print(f"... [total {len(txt)} chars]")
