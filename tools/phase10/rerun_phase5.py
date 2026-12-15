"""E78 (PREREG10 D): the Phase 5 experiments (E40-E43, E47) rerun on engine revision 8 in the separate checkout.

    python tools/phase10/rerun_phase5.py <checkout> [--exps E40,E41,E42,E43,E47] [--procs 14]

One task per cell: `experiments/phase5/run_phase5.py run --exp <exp> --cells <i> --part c<i> --fixpoint`, run in the
checkout with LUNARSIM_ENGINE_REV=8, at most `procs` at once. Each cell writes its own part file (the runner reads every
results/<exp>_runs.*.csv). The stored revision-7 run files must have been removed from the checkout first.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


def cells(py: str, wt: str, exp: str) -> int:
    out = subprocess.run([py, "experiments/phase5/run_phase5.py", "list", "--exp", exp], cwd=wt, capture_output=True, text=True)
    return sum(1 for line in out.stdout.splitlines() if line.strip()[:1].isdigit())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("checkout")
    ap.add_argument("--exps", default="E40,E41,E42,E43,E47")
    ap.add_argument("--procs", type=int, default=14)
    a = ap.parse_args(argv)
    py, wt = sys.executable, os.path.abspath(a.checkout)
    env = {**os.environ, "LUNARSIM_ENGINE_REV": "8", "PYTHONWARNINGS": "ignore"}
    tasks = [(e, i) for e in a.exps.split(",") for i in range(cells(py, wt, e))]
    logdir = os.path.join(wt, ".rerun_logs")
    os.makedirs(logdir, exist_ok=True)
    print(f"{len(tasks)} cells, {a.procs} at once", flush=True)

    def one(t):
        e, i = t
        with open(os.path.join(logdir, f"{e}_c{i}.log"), "w") as log:
            # --max-seconds: the runner's default (540 s, and a watchdog 60 s later) is for its chunked use; one cell here
            r = subprocess.run([py, "experiments/phase5/run_phase5.py", "run", "--exp", e, "--cells", str(i), "--part", f"c{i}",
                                "--fixpoint", "--max-seconds", "36000"],
                               cwd=wt, env=env, stdout=log, stderr=subprocess.STDOUT)
        return e, i, r.returncode

    t0, bad = time.time(), []
    with ThreadPoolExecutor(a.procs) as ex:
        futs = [ex.submit(one, t) for t in tasks]
        for k, f in enumerate(as_completed(futs), 1):
            e, i, rc = f.result()
            if rc:
                bad.append((e, i, rc))
            if k % 10 == 0 or k == len(tasks):
                print(f"  {k}/{len(tasks)} cells, {time.time() - t0:.0f} s, {len(bad)} failed", flush=True)
    for e, i, rc in bad:
        print(f"FAILED {e} cell {i} (exit {rc}); see {logdir}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
