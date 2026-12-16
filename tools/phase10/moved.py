"""E78 (PREREG10 D): what moved when the experiments were rerun on engine revision 8.

    python tools/phase10/moved.py <rev8 checkout> [files...]     -> results/E78_rev8_moved.json

For each result file (default: every result JSON the rerun checkout changed), the stored revision-7 file in this checkout and the revision-8 file in the
rerun checkout are walked side by side. Reported: every text leaf that changed (readings such as "sooner" / "no
difference shown", verdicts such as "supported" / "not supported", booleans), and every number that moved by more than
5 % (and more than 1e-9), with its path. Leaves present on one side only are listed as such. Run-time, code-stamp and
date fields are ignored.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from typing import Any, Dict, List

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def rerun_files(wt: str) -> List[str]:
    """Every result JSON the rerun checkout changed (top level of results/; per-run parts are not readings)."""
    out = subprocess.run(["git", "-C", wt, "status", "--porcelain", "--untracked-files=all", "--", "results"],
                         capture_output=True, text=True, check=True).stdout
    names = [ln[3:].strip().strip('"') for ln in out.splitlines()]
    return sorted(n[len("results/"):] for n in names if n.endswith(".json") and n.count("/") == 1)
IGNORE = ("run_s", "seconds", "compute", "code", "lunarsim", "made", "date", "when", "sha", "stamp", "wall", "cpu",
          "peak", "rss", "elapsed", "time_s", "git")
REL = 0.05


def leaves(o: Any, path: str = "") -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    if isinstance(o, dict):
        for k, v in o.items():
            if any(w in str(k).lower() for w in IGNORE):
                continue
            out.update(leaves(v, f"{path}.{k}" if path else str(k)))
    elif isinstance(o, list) and (len(o) <= 200 or any(isinstance(v, (dict, list)) for v in o)):
        # records (pairs, cells, rows) are walked however many; only long runs of plain numbers are skipped
        for i, v in enumerate(o):
            out.update(leaves(v, f"{path}[{i}]"))
    elif not isinstance(o, list):
        out[path] = o
    return out


def compare(a: Any, b: Any) -> Dict[str, List[Dict[str, Any]]]:
    A, B = leaves(a), leaves(b)
    text, nums, only = [], [], []
    for k in sorted(set(A) | set(B)):
        if k not in A or k not in B:
            only.append({"path": k, "side": "rev7 only" if k in A else "rev8 only"})
            continue
        x, y = A[k], B[k]
        if isinstance(x, bool) or isinstance(y, bool) or isinstance(x, str) or isinstance(y, str) or x is None or y is None:
            if x != y:
                text.append({"path": k, "rev7": x, "rev8": y})
        elif isinstance(x, (int, float)) and isinstance(y, (int, float)):
            if (isinstance(x, float) and math.isnan(x)) and (isinstance(y, float) and math.isnan(y)):
                continue
            d = abs(y - x)
            if d > 1e-9 and d > REL * max(abs(x), abs(y), 1e-12):
                nums.append({"path": k, "rev7": x, "rev8": y})
    return {"changed_text": text, "moved_numbers": nums, "one_side_only": only}


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    wt = os.path.abspath(argv[0])
    files = argv[1:] or rerun_files(wt)
    out = {"experiment": "E78", "registered": "docs/phase10/PREREG10.md section D",
           "rule": "text leaves that changed; numbers that moved by more than 5 %", "files": {}}
    for f in files:
        # the revision-7 file: results/rev7/ once tools/phase10/adopt_rev8.py has run, else the stored one
        p7 = os.path.join(ROOT, "results", "rev7", f)
        p7 = p7 if os.path.isfile(p7) else os.path.join(ROOT, "results", f)
        p8 = os.path.join(wt, "results", f)
        if not (os.path.isfile(p7) and os.path.isfile(p8)):
            out["files"][f] = {"missing": [s for s, p in (("rev7", p7), ("rev8", p8)) if not os.path.isfile(p)]}
            continue
        r = compare(json.load(open(p7, encoding="utf-8")), json.load(open(p8, encoding="utf-8")))
        out["files"][f] = {"changed_text": len(r["changed_text"]), "moved_numbers": len(r["moved_numbers"]), **r}
        print(f"{f}: {len(r['changed_text'])} readings changed, {len(r['moved_numbers'])} numbers moved > 5 %")
        for t in r["changed_text"][:40]:
            print(f"   {t['path']}: {t['rev7']!r} -> {t['rev8']!r}")
    with open(os.path.join(ROOT, "results", "E78_rev8_moved.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main())
