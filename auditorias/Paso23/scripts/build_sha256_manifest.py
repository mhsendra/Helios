from pathlib import Path
from datetime import datetime,timezone
import csv,hashlib
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/"MANIFIESTO_SHA256.csv"
rows=[]
for path in sorted(ROOT.rglob("*")):
    if not path.is_file() or path.resolve()==MANIFEST.resolve():
        continue
    stat=path.stat()
    modified=datetime.fromtimestamp(stat.st_mtime,timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
    rows.append((path.relative_to(ROOT).as_posix(),stat.st_size,hashlib.sha256(path.read_bytes()).hexdigest(),modified))
with MANIFEST.open("w",encoding="utf-8",newline="") as handle:
    writer=csv.writer(handle)
    writer.writerow(["path","bytes","sha256","modified_utc"])
    writer.writerows(rows)
print(f"Hashed {len(rows)} files; manifest is excluded from its own hash.")
