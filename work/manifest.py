"""Rewrite data/manifest.tsv from the files staged under data/ (path, size, mtime UTC, sha256)."""
import hashlib
from datetime import datetime, timezone
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
SKIP = {"README.md", ".gitignore", "manifest.tsv"}

lines = ["relative_path\tsize_bytes\tmodified_utc\tsha256"]
for p in sorted(DATA.rglob("*")):
    if p.is_file() and p.name not in SKIP and p.name != ".DS_Store":
        st = p.stat()
        mtime = datetime.fromtimestamp(st.st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        lines.append(f"data/{p.relative_to(DATA)}\t{st.st_size}\t{mtime}\t{hashlib.sha256(p.read_bytes()).hexdigest()}")
(DATA / "manifest.tsv").write_text("\n".join(lines) + "\n")
print(f"{len(lines) - 1} files")
