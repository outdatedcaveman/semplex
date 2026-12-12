"""Spike 250: Adam under label smoothing vs GD's beta(margin) curve. See SPIKE_250_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike238 as S238
from experiments import spike240 as S240

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike250_raw"
OUT = ROOT / "experiments" / "results" / "spike250.json"
EPS = (0.1, 0.01, 0.001); A0, A1 = 1.146, 1.072


def run(e):
    e = float(e); RAW.mkdir(parents=True, exist_ok=True)
    (RAW / f"adam_eps{e}.json").write_text(json.dumps(S240.train(e, "adam", (4000,), 22_401)))


def analyse():
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    pts = []; fits = []
    for e in EPS:
        s = json.loads((RAW / f"adam_eps{e}.json").read_text())["4000"]; f = np.array(s["fit"], bool); fits.append(float(f.mean()))
        b = S238.beta(s, pn, f"ad{e}"); m = float(np.median(np.array(s["m_mean"])[f])); pts.append({"eps": e, "beta": b, "m": m})
    prev = json.loads((ROOT / "experiments" / "results" / "spike240.json").read_text())["adam"]
    allp = pts + [{"eps": 0.0, "beta": p["beta"], "m": p["m"]} for p in prev]
    gap = [(A0 + A1 * np.log(p["m"]) - p["beta"]) / p["beta"] for p in pts]
    x = np.log([p["m"] for p in allp]); y = np.array([p["beta"] for p in allp]); X = np.vstack([np.ones_like(x), x]).T
    a, b = np.linalg.lstsq(X, y, rcond=None)[0]; r2 = 1 - ((y - X @ [a, b]) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    ok = min(fits) >= 0.5; r6 = lambda v: round(v, 6); nv = lambda s: "NO VERDICT" if not ok else s
    res = {"points": pts, "unsmoothed": prev, "gap": [float(g) for g in gap], "adam_fit": {"a": float(a), "b": float(b), "r2": float(r2)}, "fit": fits}
    res["verdicts"] = {"H250.1": nv("HELD" if all(r6(g) >= 0.06 for g in gap) else "BROKEN" if all(r6(g) <= 0.03 for g in gap) else "NEITHER"),
                       "H250.2": nv("HELD" if r6(r2) >= 0.90 else "BROKEN" if r2 < 0.70 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else analyse()
