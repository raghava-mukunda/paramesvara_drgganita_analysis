"""Generate a machine-readable register of source-critical equation variants."""
import csv
from pathlib import Path
from research.manuscript_variants import variant_differences

rows = variant_differences("Jupiter") + variant_differences("Saturn")
out = Path("outputs/research/manuscript_variants.csv")
out.parent.mkdir(parents=True, exist_ok=True)
with out.open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(f"Wrote {len(rows)} variant rows to {out}")
