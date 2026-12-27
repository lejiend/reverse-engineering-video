#!/usr/bin/env python3
"""The study notes: what was done to each video and what was studied (owner's rule, 2026-12-17).

Every tool calls log() so the process writes itself into <slug>/process.json. Claude adds the
steps a tool cannot know about (what he looked at, what he decided) with:

  notes.py <slug> "<step>" "<what was done / looked at / decided>"

report.py turns process.json + breakdown.json ("studied", "lessons", "unsure") into
<slug>/STUDY.md and the shared LIBRARY.md.
"""
import datetime
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import APP  # noqa: E402

ROOT = APP / "output" / "reverse-engineering-video"


def log(d, step, detail):
    f = Path(d) / "process.json"
    rows = json.loads(f.read_text()) if f.exists() else []
    rows.append({"when": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "step": step, "detail": detail})
    f.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 4 or not (ROOT / sys.argv[1]).is_dir():
        sys.exit(__doc__)
    log(ROOT / sys.argv[1], sys.argv[2], sys.argv[3])
    print("noted")
