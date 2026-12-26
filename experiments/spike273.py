"""Spike 273: uniform normalisation vs uniform non-meeting on Synesism F-12 testers.
usage: python spike273.py CHECKS_DIR OUT_JSON   (CHECKS_DIR = synesism hott-ultimate/literature/checks)"""
import itertools
import json
import sys
import time

CHECKS, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, CHECKS)
from finite_pool import normal, duplicators, plug  # noqa: E402
from two_duplicators import explore  # noqa: E402

PLAN = {2: 10, 3: 9}
MAX_DUP = 6


def run():
    pool = duplicators(MAX_DUP)
    res = {"pool_size": len(pool), "plan": PLAN, "max_dup": MAX_DUP, "by_k": {}}
    for k, maxsz in PLAN.items():
        configs = []
        for sz in range(k, maxsz + 1):
            configs += normal(sz, frozenset(), frozenset(range(k)))
        n_expl = capped = 0
        uni_sn = uni_nm = exceptions = 0
        examples = []
        t0 = time.time()
        for cfg in configs:
            all_sn, all_h, witness = True, True, None
            for ds in itertools.product(pool, repeat=k):
                H, S = explore(plug(cfg, ds))
                n_expl += 1
                if S is None:
                    capped += 1; all_sn = False
                elif S is False:
                    all_sn = False
                if not H:
                    all_h = False
                    if witness is None: witness = ds
                if not all_sn and not all_h:
                    break
            uni_sn += all_sn; uni_nm += all_h
            if all_sn and not all_h:
                exceptions += 1
                if len(examples) < 20: examples.append({"config": repr(cfg), "meeting_choice": repr(witness)})
        res["by_k"][str(k)] = {"configs": len(configs), "explorations": n_expl, "capped": capped,
                               "uniformly_sn": uni_sn, "uniformly_non_meeting": uni_nm,
                               "exceptions": exceptions, "examples": examples, "seconds": round(time.time() - t0)}
        print(k, res["by_k"][str(k)], flush=True)
        with open(OUT, "w", encoding="utf-8") as f: json.dump(res, f, indent=1)
    ex = sum(v["exceptions"] for v in res["by_k"].values())
    cap = sum(v["capped"] for v in res["by_k"].values()) / max(1, sum(v["explorations"] for v in res["by_k"].values()))
    res["capped_fraction"] = cap
    res["verdicts"] = {"H273.1": "BROKEN" if ex >= 1 else ("HELD" if cap <= 0.05 else "NEITHER"),
                       "H273.2": "SCORED BY HAND" if ex >= 1 else "NOT SCORED (H273.1 not broken)"}
    with open(OUT, "w", encoding="utf-8") as f: json.dump(res, f, indent=1)
    print(json.dumps(res["verdicts"]), "capped fraction", cap)


if __name__ == "__main__":
    run()
