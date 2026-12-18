from pathlib import Path
import hashlib,csv
R=Path(__file__).parents[1]
target=R/"MANIFIESTO_SHA256.csv"
excluded={"backups",".pytest_cache","__pycache__"}
rows=[]
for p in sorted(R.rglob("*")):
    if not p.is_file() or p==target or excluded.intersection(p.parts):continue
    rows.append((p.relative_to(R).as_posix(),hashlib.sha256(p.read_bytes()).hexdigest(),p.stat().st_size))
with target.open("w",encoding="utf-8",newline="") as f:
    w=csv.writer(f);w.writerow(["path","sha256","bytes"]);w.writerows(rows)
print(f"Manifest rows: {len(rows)}; manifest excluded from its own hash.")
