"""Spike 264: the alignment principle (accuracy where truth is cheap under the learner's energy). See SPIKE_264_REPORT.md."""
import json, pathlib, sys
import numpy as np
from scipy.stats import spearmanr, rankdata
from cerp import loglin
from experiments import spike139 as S139
from experiments import spike210 as S210
from experiments import spike228 as S228
from experiments import spike230 as S230
from experiments import spike247 as S247

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike264.json"
K, NT = 16, 100


def analyse():
    T = json.loads((S139.RAW / "runs.json").read_text())["tasks"][:NT]; S210.FEATS.update(S230.feats())
    tf, _ = S247.rows_for(S228.RAW / "tf_nets.json"); _, mlp = S230.rows()
    bt = float(loglin.fit(S210.groups(tf, "L_TV", "nets"), 1)[0][0]); bm = float(loglin.fit(S210.groups(mlp, "L_PN", "nets"), 1)[0][0])
    rows = []
    for (f, c, cost), rt, rm in zip(T, tf, mlp):
        held = [x for x in range(K) if not (c >> x) & 1]; comps = [cc["g"] for cc in rt["comps"]]
        agr = np.array([np.mean([((g >> x) & 1) == ((f >> x) & 1) for x in held]) for g in comps])
        tv = np.array([S230.tvr(g, 1) for g in comps]); pnv = np.array([cc.get("P", 0.0) for cc in rm["comps"]])
        ti = comps.index(f) if f in comps else None
        if ti is None:
            continue
        ct, cm = np.array(rt["nets"]), np.array(rm["nets"])
        if ct.sum() == 0 or cm.sum() == 0:
            continue
        acc_t = float(ct @ agr / ct.sum()); acc_m = float(cm @ agr / cm.sum())
        pt = np.exp(-bt * tv - (-bt * tv).max()); pt /= pt.sum(); pm = np.exp(-bm * pnv - (-bm * pnv).max()); pm /= pm.sum()
        rows.append({"task": rt["task"], "cost": cost, "acc_tf": acc_t, "acc_mlp": acc_m, "rank_tv": float(rankdata(tv)[ti]),
                     "rank_pn": float(rankdata(pnv)[ti]), "pred_tf": float(pt @ agr), "pred_mlp": float(pm @ agr)})
    d = np.array([r["acc_tf"] - r["acc_mlp"] for r in rows]); dr = np.array([r["rank_pn"] - r["rank_tv"] for r in rows])
    r1 = float(spearmanr(d, dr).correlation)
    rt_ = float(spearmanr([r["pred_tf"] for r in rows], [r["acc_tf"] for r in rows]).correlation)
    rm_ = float(spearmanr([r["pred_mlp"] for r in rows], [r["acc_mlp"] for r in rows]).correlation)
    r6 = lambda x: round(x, 6)
    res = {"n_tasks": len(rows), "beta_tv_tf": bt, "beta_pn_mlp": bm, "mean_acc_tf": float(np.mean([r["acc_tf"] for r in rows])),
           "mean_acc_mlp": float(np.mean([r["acc_mlp"] for r in rows])), "rho_alignment": r1, "rho_pred_tf": rt_, "rho_pred_mlp": rm_,
           "verdicts": {"H264.1": "HELD" if r6(r1) >= 0.30 else "BROKEN" if r1 <= 0 else "NEITHER",
                        "H264.2": "HELD" if min(rt_, rm_) >= 0.50 else "BROKEN" if min(rt_, rm_) < 0.20 else "NEITHER"}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
