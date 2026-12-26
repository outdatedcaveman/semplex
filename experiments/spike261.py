"""Spike 261: random-init prior conditioned on the data vs trained completions. See SPIKE_261_REPORT.md."""
import json, math, pathlib, sys
import numpy as np
from experiments import spike210 as S210
from experiments import spike228 as S228
from experiments import spike230 as S230
from experiments import spike247 as S247

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike261_raw"
OUT = ROOT / "experiments" / "results" / "spike261.json"
n, K, D, FF, W, N, BATCH = 4, 16, 32, 64, 32, 4_000_000, 20_000
POW = (1 << np.arange(K)).astype(np.int64)


def prior_tf():
    import torch
    torch.manual_seed(26_100); torch.set_num_threads(3); bits = torch.tensor([[(x >> i) & 1 for i in range(n)] for x in range(K)])
    ln = lambda x: (x - x.mean(-1, keepdim=True)) / (x.std(-1, keepdim=True) + 1e-5); counts = np.zeros(1 << K, np.int64)
    with torch.no_grad():
        for b in range(N // BATCH):
            B = BATCH; P = lambda *s: torch.randn(B, *s) * (1 / np.sqrt(s[-2] if len(s) > 1 else D))
            emb = torch.randn(B, 2, D) * 0.5; pos = torch.randn(B, n, D) * 0.5; out = torch.randn(B, D) / np.sqrt(D)
            x = emb[torch.arange(B)[:, None, None], bits[None].expand(B, K, n)] + pos[:, None]
            for l in range(2):
                q, k, v, o = P(D, D), P(D, D), P(D, D), P(D, D); f1, f2 = P(D, FF), P(FF, D); h = ln(x)
                a = torch.softmax(torch.einsum("bxtd,bde->bxte", h, q) @ torch.einsum("bxtd,bde->bxte", h, k).transpose(-1, -2) / np.sqrt(D), -1)
                x = x + torch.einsum("bxte,bed->bxtd", a @ torch.einsum("bxtd,bde->bxte", h, v), o)
                x = x + torch.einsum("bxtf,bfd->bxtd", torch.tanh(torch.einsum("bxtd,bdf->bxtf", ln(x), f1)), f2)
            z = torch.einsum("bxd,bd->bx", ln(x).mean(2), out); g = ((z >= 0).numpy().astype(np.int64) * POW).sum(1)
            np.add.at(counts, g, 1)
            if b % 20 == 0:
                print("tf", b, flush=True)
    return counts


def prior_mlp():
    rng = np.random.default_rng(26_101); XS = (2 * np.array([[(x >> i) & 1 for i in range(n)] for x in range(K)]) - 1).astype(np.float32)
    counts = np.zeros(1 << K, np.int64)
    for b in range(N // BATCH):
        W1 = rng.normal(0, 0.5, (BATCH, W, n)).astype(np.float32); b1 = rng.normal(0, 0.5, (BATCH, W)).astype(np.float32); W2 = rng.normal(0, 0.5, (BATCH, W)).astype(np.float32)
        z = np.einsum("bxh,bh->bx", np.tanh(np.einsum("bhn,xn->bxh", W1, XS) + b1[:, None]), W2); g = ((z >= 0).astype(np.int64) * POW).sum(1)
        np.add.at(counts, g, 1)
    return counts


def run(which):
    RAW.mkdir(parents=True, exist_ok=True); c = prior_tf() if which == "tf" else prior_mlp(); np.save(RAW / f"prior_{which}.npy", c)
    print(which, "distinct functions", int((c > 0).sum()), flush=True)


def prior_ll(R, counts):
    tot = 0.0; Nr = 0; cov = []
    for r in R:
        c = np.array([counts[cc["g"]] for cc in r["comps"]], float) + 0.5; p = c / c.sum(); k = np.array(r["nets"])
        tot += (k * np.log(p)).sum(); Nr += k.sum(); cov.append(float((c > 0.5).mean()))
    return tot / Nr, float(np.mean(cov))


def analyse():
    S210.FEATS.update(S230.feats()); ct, cm = np.load(RAW / "prior_tf.npy"), np.load(RAW / "prior_mlp.npy")
    tf, _ = S247.rows_for(S228.RAW / "tf_nets.json"); _, mlp = S230.rows()
    lt, covt = prior_ll(tf, ct); lm, covm = prior_ll(mlp, cm)
    res = {"transformer": {"prior": lt, "coverage": covt, "L_TV": S210.heldout(tf, "L_TV")[0], "L_MS": S210.heldout(tf, "L_MS")[0]},
           "mlp": {"prior": lm, "coverage": covm, "L_PN": S210.heldout(mlp, "L_PN")[0], "L_TV": S210.heldout(mlp, "L_TV")[0]},
           "cross": {"tf_prior_on_mlp": prior_ll(mlp, ct)[0], "mlp_prior_on_tf": prior_ll(tf, cm)[0]}}
    t, m = res["transformer"], res["mlp"]; d1 = t["prior"] - t["L_TV"]; d2 = m["L_PN"] - m["prior"]; r6 = lambda x: round(x, 6)
    res.update({"d_prior_TV_tf": d1, "d_PN_prior_mlp": d2,
                "verdicts": {"H261.1": "HELD" if d1 >= 0 else "BROKEN" if r6(d1) <= -0.30 else "NEITHER",
                             "H261.2": "HELD" if r6(d2) >= 0.30 else "BROKEN" if d2 <= 0 else "NEITHER"}})
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else analyse()
