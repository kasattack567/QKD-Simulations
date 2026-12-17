"""Canonicalise generated text whitespace without changing numerical values."""
import sys
from pathlib import Path

root = Path(sys.argv[1])
for path in sorted(root.glob("*")):
    if path.suffix in {".csv", ".svg"}:
        path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n")
