#!/usr/bin/env python3
"""
Enriches /raw/*.json for pages 1-6 with Tafsir Ibn Kathir (id=169) from api.quran.com/api/v4
"""
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw"

def clean_html(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def fetch_tafsir_page(page: int) -> dict:
    url = f"https://api.quran.com/api/v4/tafsirs/169/by_page/{page}"
    req = urllib.request.Request(url, headers={"User-Agent": "quran-md-enricher/0.1"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))

def main():
    updated = 0
    for page in range(1, 7):
        try:
            data = fetch_tafsir_page(page)
            for t in data.get("tafsirs", []):
                vk = t.get("verse_key", "")
                if ":" not in vk:
                    continue
                s, a = map(int, vk.split(":"))
                f = RAW_DIR / f"{s:03d}-{a:03d}.json"
                if not f.exists():
                    continue
                rec = json.loads(f.read_text(encoding="utf-8"))
                snippet = clean_html(t.get("text", ""))[:1200]
                if snippet:
                    rec["sunni_perspectives"]["tafsir_summary"] = snippet
                    if "Tafsir Ibn Kathir" not in rec["sunni_perspectives"]["tafsir_sources"]:
                        rec["sunni_perspectives"]["tafsir_sources"].append("Tafsir Ibn Kathir")
                    f.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
                    updated += 1
        except Exception as e:
            print(f"Page {page} tafsir fetch warning: {e}")
    print(f"Enriched {updated} verse(s) with Tafsir Ibn Kathir.")

if __name__ == "__main__":
    main()
