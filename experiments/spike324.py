"""Spike 324: capacity of all 39,552 three-neuron tasks (m = 4, unit weights) via slack regions (C port).

python -m experiments.spike324 run      -> experiments/results/spike324_raw.txt  (f F0 F1 F2 F3 F4)
python -m experiments.spike324 analyse  -> experiments/results/spike324.json
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

from experiments.spike302 import counts, single_neuron, ROOT, M
from experiments.spike317 import classes
from experiments.spike311 import FULL

RES = ROOT / "experiments" / "results"


def three():
    c0 = counts(0)
    w2 = {int(l.split()[2]) for l in (ROOT / "experiments/results/spike291_raw/A_u0.txt").read_text().split("\n") if l.strip()}
    sn = single_neuron(M)
    return sorted(f for f, c in c0.items() if c > 0 and f not in w2 and f not in sn and f not in (0, FULL))


def run(workers=4):
    exe = pathlib.Path(tempfile.gettempdir()) / "spike324_cap"
    subprocess.run(["gcc", "-O3", "-march=native", "-o", str(exe), str(ROOT / "experiments/c/spike324_cap.c")], check=True)
    fs = three()
    shards = [fs[i::workers] for i in range(workers)]
    def go(sh):
        return subprocess.run([str(exe)], input="\n".join(map(str, sh)) + "\n", capture_output=True, text=True, check=True).stdout
    with ThreadPoolExecutor(workers) as ex:
        outs = list(ex.map(go, shards))
    lines = sorted((l for o in outs for l in o.split("\n") if l.strip()), key=lambda l: int(l.split()[0]))
    (RES / "spike324_raw.txt").write_text("\n".join(lines) + "\n")


def analyse():
    c0, c1 = counts(0), counts(1)
    c2 = {}
    for l in (RES / "spike313_raw/m4_u2.txt").read_text().split("\n"):
        if l.strip():
            _, _, f, c = l.split(); c2[int(f)] = int(c)
    F = {}
    for l in (RES / "spike324_raw.txt").read_text().split("\n"):
        if l.strip():
            v = list(map(int, l.split())); F[v[0]] = v[1:]
    fs = three()
    bad1 = [f for f in fs if F[f][0] != c0[f] or c0[f] + F[f][1] != c1.get(f, 0) or c0[f] + 2 * F[f][1] + F[f][2] != c2.get(f, 0)]
    cl, _ = classes()
    sg, w2 = set(cl["slice_gap"]), set(cl["weight2"])
    kap = {f: max(k for k in range(5) if F[f][k] > 0) for f in fs}
    bad2 = [f for f in fs if (kap[f] > 0) != (f in sg or f in w2) or (f in sg and kap[f] != 1) or (f in w2 and kap[f] != 2)]
    bad3 = [f for f in fs if F[f][3] > 0]
    out = {"n_tasks": len(fs), "n_missing": len([f for f in fs if f not in F]), "fail_counted": bad1[:20], "n_fail_counted": len(bad1),
           "kappa_hist": {k: sum(1 for f in fs if kap[f] == k) for k in range(5)}, "fail_kappa": bad2[:20], "n_fail_kappa": len(bad2),
           "n_F3_pos": len(bad3),
           "verdicts": {"H324.1": "HELD" if not bad1 else "BROKEN", "H324.2": "HELD" if not bad2 else "BROKEN",
                        "H324.3": "HELD" if not bad3 else "BROKEN"}}
    (RES / "spike324.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
