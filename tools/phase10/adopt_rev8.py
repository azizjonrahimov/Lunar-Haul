"""E78 (PREREG10 D), last step: the results rerun on engine revision 8 become the stored results.

    python tools/phase10/adopt_rev8.py <rev8 checkout> [--dry-run]     -> results/..., results/rev7/..., results/ENGINE_REV.json

The rerun checkout (a worktree of commit BASE, where every stored revision-7 output of the rerun experiments was
deleted and rebuilt with LUNARSIM_ENGINE_REV=8) is compared with BASE by git. Every output file it changed or added
under results/ (and the calibrated design data/scenarios/E46-design.json, and the site's data of the rerun traces,
data/atc/protocol/ and data/atc/trace_pair/) is copied into this checkout. The
revision-7 version of each replaced reading file (JSON, and the calibrated design) is kept at results/rev7/<same path>;
the revision-7 run tables (CSV) and per-run part directories (*_parts/) stay in git history at BASE (named in the
manifest), where `git show 39741ad:<path>` gives them back. A run file the checkout wrote as per-cell parts
(<name>_runs.c<i>.csv, run_phase5.py --part) is merged back into the single file it replaces, cells in order.

results/ENGINE_REV.json lists which stored results are on which engine, so that nothing on revision 7 is mistaken for
a revision-8 result after the default changed.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
from typing import Dict, List

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = "39741ad"            # the commit the rerun checkout was made from (PREREG10 D fixed)
SKIP = (".rerun_logs/", ".legbug/")
PART = re.compile(r"^results/(?P<stem>[A-Za-z0-9]+)_runs\.c(?P<i>\d+)\.csv$")


def git(wt: str, *args: str) -> str:
    return subprocess.run(["git", "-C", wt, *args], capture_output=True, text=True, check=True).stdout


def changes(wt: str) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for line in git(wt, "status", "--porcelain", "--untracked-files=all", "--", "results", "data/scenarios",
                    "data/atc/protocol", "data/atc/trace_pair").splitlines():
        st, path = line[:2].strip(), line[3:].strip().strip('"')
        if not any(path.startswith(s) for s in SKIP):
            out[path] = st
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("checkout")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    wt = os.path.abspath(a.checkout)
    ch = changes(wt)
    parts: Dict[str, List[str]] = {}
    for p in list(ch):
        m = PART.match(p)
        if m:
            parts.setdefault(m["stem"], []).append(p)
            del ch[p]
    deleted = [p for p, s in ch.items() if s == "D"]
    merged: Dict[str, str] = {}
    for stem, ps in parts.items():
        # the single run file the parts replace: the deleted results/<stem>_runs*.csv (E40_runs.csv, E41_runs.lead.csv)
        cand = [d for d in deleted if re.match(rf"^results/{stem}_runs(\.[a-z]+)?\.csv$", d)]
        if len(cand) != 1:
            raise SystemExit(f"{stem}: parts {len(ps)} but replaced files {cand}")
        merged[cand[0]] = stem
        ps.sort(key=lambda p: int(PART.match(p)["i"]))
    rev8_files, rev7_kept, removed = [], [], []
    for path, st in sorted(ch.items()):
        if path in merged:
            continue
        in_parts = "_parts/" in path
        if st != "??" and not in_parts and path.endswith(".json") and not path.startswith("data/atc/"):
            rev7_kept.append(path)
        if st == "D" and not os.path.exists(os.path.join(wt, path)):
            if in_parts:
                removed.append(path)        # an old part the rerun did not write again (none expected)
            continue
        rev8_files.append(path)
    for path in merged:
        rev7_kept.append(path)
        rev8_files.append(path)
    print(f"{len(rev8_files)} files from revision 8 ({len(merged)} merged from parts), {len(rev7_kept)} revision-7 "
          f"copies kept in results/rev7/, {len(removed)} old parts not rewritten")
    if removed:
        print("  not rewritten:", removed[:10])
    if a.dry_run:
        for p in rev8_files[:40]:
            print("  ", p)
        return 0
    for path in rev7_kept:                                  # the revision-7 file, from BASE
        dst = os.path.join(ROOT, "results", "rev7", path[len("results/"):] if path.startswith("results/") else path)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as fh:
            fh.write(subprocess.run(["git", "-C", wt, "show", f"{BASE}:{path}"], capture_output=True, check=True).stdout)
    for path in rev8_files:
        dst = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if path in merged:
            frames = [pd.read_csv(os.path.join(wt, p), low_memory=False) for p in parts[merged[path]]]
            pd.concat(frames, ignore_index=True, sort=False).to_csv(dst, index=False, lineterminator="\n")
        else:
            shutil.copyfile(os.path.join(wt, path), dst)
    for path in removed:
        os.remove(os.path.join(ROOT, path))
    manifest = {
        "default_engine": "revision 8 (lunarsim/p8.py; Scenario.p8 unset), since Phase 10",
        "rerun_on_rev8": "E78 (docs/phase10/PREREG10.md D): these files were rebuilt on revision 8 with their own seeds",
        "rev8": sorted(rev8_files),
        "rev7_copies": "results/rev7/ holds the revision-7 version of each replaced reading file (JSON); the "
                       f"revision-7 run tables (CSV) and *_parts/ directories are at commit {BASE} (git show {BASE}:<path>)",
        "code_stamps": "the rerun cells carry the code fingerprint of the rerun checkout (commit 39741ad with the "
                       "shared leg-entry fix, run with LUNARSIM_ENGINE_REV=8); this checkout differs from it by the "
                       "change of default in lunarsim/p8.py, which gives the same engine",
        "kept_as_published": "ATC_learned_eval.json and ATC_learned_eval_rerun.json are the learned bid's evaluations of "
                             "27 October and 12 November as they stood (the current one is ATC_learned_eval_fixpoint.json)",
        "rev8_by_design": "Phases 8-10 (E71 and E73 ran both engines; E74-E77 ran revision 8)",
        "rev7_not_rerun": "Phases 1-4 (E1-E39) and the experiments that do not use the engine's accounting (E44, E45, "
                          "E47's encounters, E52, E55-E56, E60, E61's routes and berms) were not rerun; their stored "
                          "rows are revision-7 results and reproduce with LUNARSIM_ENGINE_REV=7",
    }
    with open(os.path.join(ROOT, "results", "ENGINE_REV.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=1)
    print("results/ENGINE_REV.json written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
