#!/usr/bin/env python3
"""
Phase 3/4: fetch FULL ARABIC classical tafsir from api.quran.com/api/v4 for
every ingested verse. Stores raw JSON per verse per work with sha256.
Works (all public-domain Arabic originals):
  id 15  Tafsir al-Tabari
  id 14  Tafsir Ibn Kathir (full Arabic)
  id 90  al-Qurtubi
Note: id 169 (abridged ENGLISH) is deliberately NOT fetched — see LICENSE_AUDIT.
"""
import json
import time
import urllib.request
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw"
SOURCES_DIR = RAW_DIR / "sources"
WORKS = {15: "tafsir_tabari", 14: "tafsir_ibn_kathir_ar", 90: "tafsir_qurtubi"}

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "quran-md-ingestor/0.2 (license-audited; PD Arabic classical tafsir)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

def main():
    fetched = skipped = 0
    for jf in sorted(RAW_DIR.glob("*.json")):
        v = json.loads(jf.read_text(encoding="utf-8"))
        s, a = v["surah_number"], v["ayah_number"]
        for tid, work in WORKS.items():
            out_dir = SOURCES_DIR / work
            out_dir.mkdir(parents=True, exist_ok=True)
            out = out_dir / f"{s:03d}-{a:03d}.json"
            if out.exists():
                skipped += 1
                continue
            try:
                url = f"https://api.quran.com/api/v4/tafsirs/{tid}/by_ayah/{s}:{a}"
                data = fetch_json(url)
                t = data.get("tafsir", {})
                if not t.get("text"):
                    print(f"[warn] {work} {s}:{a}: empty text")
                    continue
                text = json.dumps(data, ensure_ascii=False, indent=1)
                out.write_text(text, encoding="utf-8")
                (out.parent / f"{s:03d}-{a:03d}.sha256").write_text(sha256(out.read_bytes()).hexdigest() + "\n")
                fetched += 1
                time.sleep(0.15)
            except Exception as e:
                print(f"[warn] {work} {s}:{a}: {e}")
    print(f"fetched {fetched}, skipped-existing {skipped}")

if __name__ == "__main__":
    main()
