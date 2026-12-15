"""Phase 8: the files the /intelligence/ page loads in the browser.

    python tools/phase8/site_data.py

site/public/intelligence/haulnet-v1.json   the model file as trained (a copy of results/haulnet/haulnet-v1.json)
site/public/intelligence/replay.json       real decisions of one evaluation year (MB-3 x 64, seed 1, the gated rule):
                                           for each, the base's state, every offer with its features, and what the
                                           Python code decided. The page runs the network again on these features;
                                           site/tests/intelligence.test.mjs checks that the two agree.

Nothing here is typed: the decisions are the log of lunarsim.haulnet.mechanism.haulnet on that run.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import warnings

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h8common as H  # noqa: E402

import numpy as np  # noqa: E402

OUT = os.path.join(H.ROOT, "site", "public", "intelligence")
FAM, M, SEED, KEEP = "MB-3", 64, 1, 60


def main() -> int:
    warnings.simplefilter("ignore")
    from lunarsim import Simulation
    from lunarsim.haulnet.infer import HaulNet
    from lunarsim.haulnet.mechanism import haulnet
    os.makedirs(OUT, exist_ok=True)
    shutil.copyfile(H.MODEL, os.path.join(OUT, "haulnet-v1.json"))
    net = HaulNet.load(H.MODEL)
    log, stats = [], {}
    sim = Simulation(H.scenario(FAM, M), haulnet(net, stats=stats, log=log), seed=SEED)
    sim.p8_job_log = []
    s = sim.run()
    by = {(round(j["t"], 9), j["veh"]): j for j in sim.p8_job_log}
    # a spread over the year, with every kind of outcome: changed, handed back, agreed
    kinds = {"changed": [d for d in log if d["pick"] != 0], "handed_back": [d for d in log if d["handed_back"]],
             "agreed": [d for d in log if d["wanted"] == 0]}
    take = []
    for name, rows in kinds.items():
        n = min(len(rows), KEEP // 3)
        take += [rows[i] for i in np.linspace(0, len(rows) - 1, n).astype(int)] if n else []
    take = sorted({id(d): d for d in take}.values(), key=lambda d: d["t"])
    r4 = lambda a: [round(float(v), 4) for v in a]                      # noqa: E731
    decisions = []
    for d in take:
        o = d["offers"][d["pick"]]
        j = by.get((round(d["t"], 9), o["veh"]))
        decisions.append({
            "t_h": round(d["t"], 2), "ctx": r4(d["ctx"]), "pick": int(d["pick"]), "wanted": int(d["wanted"]),
            "handed_back": bool(d["handed_back"]),
            "offers": [{"veh": x["veh"], "owner": x["owner"], "cls": x["cls"], "at": x["at"], "from": x["from"],
                        "route": x["route"], "kg": x["kg"], "items": len(x["items"]), "urgent": x["urgent"], "bid": x["bid"],
                        "x": r4(d["X"][k])} for k, x in enumerate(d["offers"])],
            "py": {"adv_mean": r4(d["adv_mean"]), "eta": [r4(e) for e in d["eta"]], "risk": [r4(e) for e in d["risk"]]},
            "outcome": None if j is None else {"plan_h": round(j["plan_h"], 3), "real_h": round(j["dur_h"], 3),
                                               "night": j["night_h"] > 0, "fault": bool(j["fault"])}})
    doc = {"format": "lunarsim-haulnet-replay", "version": 1, "family": FAM, "multiplier": M, "seed": SEED, "engine": "rev8",
           "model": "haulnet-v1", "features": {"offer": net.offer_features, "context": net.context_features},
           "year": {"decisions_with_a_choice": stats["with_choice"], "wanted_other": stats["wanted_other"],
                    "changed": stats["changed"], "handed_back": stats["handed_back"], "jobs": int(s["jobs"]),
                    "urgent_delay_h": H.summarise(sim, s)["urgent_delay_cens_h"]},
           "fleet": [{"veh": v.id, "owner": v.owner, "cls": v.cls.name, "capacity_kg": v.cls.capacity_kg} for v in sim.vehicles],
           "decisions": decisions}
    with open(os.path.join(OUT, "replay.json"), "w", encoding="utf-8") as fh:
        json.dump(doc, fh, separators=(",", ":"))
    print(f"replay: {len(decisions)} decisions of {stats['with_choice']} ({stats['changed']} changed, {stats['handed_back']} handed back); "
          f"{os.path.getsize(os.path.join(OUT, 'replay.json')) / 1e3:.0f} kB; model {os.path.getsize(os.path.join(OUT, 'haulnet-v1.json')) / 1e3:.0f} kB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
