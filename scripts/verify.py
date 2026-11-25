#!/usr/bin/env python3
"""
Verification Gate for quran.md
Validates all /raw/*.json files for required fields and schema integrity.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw"

REQUIRED_KEYS = [
    "schema_version", "verse_key", "surah_number", "ayah_number",
    "page", "arabic_text", "sunni_perspectives", "shia_perspectives",
    "isnad_matn_audit"
]

def main():
    errors = 0
    files = sorted(RAW_DIR.glob("*.json"))
    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            for k in REQUIRED_KEYS:
                if k not in data:
                    print(f"[FAIL] {f.name}: missing {k}")
                    errors += 1
        except Exception as e:
            print(f"[FAIL] {f.name}: invalid JSON ({e})")
            errors += 1
    print(f"Verified {len(files)} files with {errors} error(s).")
    sys.exit(1 if errors else 0)

if __name__ == "__main__":
    main()
