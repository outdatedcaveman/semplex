"""Spike 103: Literature-derived probes evaluated strictly under null controls.

  - Part 103A: Bounded-observer epiplexity (arXiv:2601.03220) and cell label noise
    on Spike 101's 6 real datasets (experiments/results/spike101.json + spike101_raw/).
  - Part 103B: Readout-Jacobian Gram (arXiv:2611.33304) and Spectral Ghost PMI operator
    (arXiv:2601.20154) on 6 irreversible Spike 81 automata x 5 seeds, calibrated strictly
    against cerp.gram_nulls N0-N6 (draws=2000) and candidate_agreement.

Usage:
  python -m experiments.spike103_lit_probes
"""

from __future__ import annotations

import json
import os
import pathlib
import sys

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from scipy.stats import pearsonr, spearmanr
from sklearn import datasets as sk_datasets
from sklearn.model_selection import StratifiedKFold
from sklearn.tree import DecisionTreeClassifier

from cerp import gram_nulls as GN
from experiments import master_principle as MP
from experiments import spike81 as S81

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS = ROOT / "experiments" / "results"
SPIKE101_PATH = RESULTS / "spike101.json"
SPIKE101_RAW = RESULTS / "spike101_raw"
OUT_PATH = RESULTS / "spike103.json"
OPENML_HOME = pathlib.Path.home() / ".cache" / "semplex_openml"

DATASETS = ("breast_cancer", "wine", "digits", "diabetes", "credit_g", "pima")
N_BITS = 6
N_CELLS = 1 << N_BITS


def _binary_entropy(p: float) -> float:
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return float(-(p * np.log2(p) + (1.0 - p) * np.log2(1.0 - p)))


def _load_raw_dataset(name: str) -> tuple[np.ndarray, np.ndarray] | None:
    if name == "breast_cancer":
        d = sk_datasets.load_breast_cancer()
        return np.asarray(d.data, float), np.asarray(d.target == 0, bool)
    if name == "wine":
        d = sk_datasets.load_wine()
        return np.asarray(d.data, float), np.asarray(d.target == 1, bool)
    if name == "digits":
        d = sk_datasets.load_digits()
        return np.asarray(d.data, float), np.asarray(d.target >= 5, bool)
    if name == "diabetes":
        d = sk_datasets.load_diabetes()
        t = d.target
        return np.asarray(d.data, float), np.asarray(t > np.median(t), bool)
    try:
        from sklearn.datasets import fetch_openml
        oid, pos = {"credit_g": ("credit-g", "bad"), "pima": ("diabetes", "tested_positive")}[name]
        d = fetch_openml(oid, version=1, as_frame=False, parser="liac-arff", data_home=str(OPENML_HOME))
        return np.asarray(d.data, float), np.asarray(d.target == pos, bool)
    except Exception:
        return None


def _compute_raw_cell_noise(X: np.ndarray, y: np.ndarray) -> dict:
    """Measure within-cell label noise before majority voting on the 6 binarized features."""
    sd = X.std(0)
    ok = sd > 0
    corr = np.zeros(X.shape[1])
    corr[ok] = np.abs([np.corrcoef(X[:, j], y)[0, 1] for j in np.where(ok)[0]])
    top = np.argsort(-corr, kind="stable")[:N_BITS]
    B = (X[:, top] > np.median(X[:, top], 0)).astype(int)
    code = B @ (1 << np.arange(N_BITS))
    cells: dict[int, list[bool]] = {}
    for c, lab in zip(code, y):
        cells.setdefault(int(c), []).append(bool(lab))

    kept = {c: labs for c, labs in cells.items() if 2 * sum(labs) != len(labs)}
    total_n = sum(len(labs) for labs in kept.values())
    ent = 0.0
    bayes_err = 0.0
    impure = 0
    for labs in kept.values():
        k = len(labs)
        p = sum(labs) / k
        ent += (k / total_n) * _binary_entropy(p)
        bayes_err += (k / total_n) * min(p, 1.0 - p)
        if 0.0 < p < 1.0:
            impure += 1
    return {
        "n_rows_kept": int(total_n),
        "n_observed_cells": int(len(kept)),
        "cell_noise_entropy_bits": float(ent),
        "cell_bayes_err": float(bayes_err),
        "impure_cell_frac": float(impure / max(len(kept), 1)),
    }


def _cv_tree_epiplexity(X_cells: np.ndarray, y_cells: np.ndarray, max_depth: int, seed: int) -> dict:
    """Stratified CV cross-entropy reduction vs marginal + shuffled control (arXiv:2601.03220 proxy)."""
    n_obs = len(y_cells)
    p_pos = float(y_cells.mean())
    marg_bits = _binary_entropy(p_pos)
    min_class = int(min(y_cells.sum(), n_obs - y_cells.sum()))
    n_splits = min(5, max(2, min_class))

    def _cv_ce(y_vec: np.ndarray) -> float:
        skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed)
        losses = []
        eps = 1.0 / (n_obs + 2.0)
        for tr, te in skf.split(X_cells, y_vec):
            clf = DecisionTreeClassifier(max_depth=max_depth, random_state=seed)
            clf.fit(X_cells[tr], y_vec[tr])
            probs = clf.predict_proba(X_cells[te])
            if probs.shape[1] == 1:
                p1 = np.full(len(te), float(clf.classes_[0]), dtype=float)
            else:
                idx1 = list(clf.classes_).index(1)
                p1 = probs[:, idx1]
            p1 = np.clip(p1, eps, 1.0 - eps)
            yt = y_vec[te]
            ce = -(yt * np.log2(p1) + (1 - yt) * np.log2(1.0 - p1))
            losses.extend(ce.tolist())
        return float(np.mean(losses))

    obs_ce = _cv_ce(y_cells)
    obs_gain = marg_bits - obs_ce

    rng = np.random.default_rng(seed + 77)
    shuf_gains = []
    for _ in range(50):
        yp = rng.permutation(y_cells)
        shuf_gains.append(marg_bits - _cv_ce(yp))
    shuf_mean = float(np.mean(shuf_gains))
    return {
        "marginal_entropy_bits": float(marg_bits),
        "cv_ce_bits": float(obs_ce),
        "epiplexity_bits": float(obs_gain),
        "shuffle_baseline_bits": shuf_mean,
        "epiplexity_excess_bits": float(obs_gain - shuf_mean),
    }


def _prequential_tree_epiplexity(X_cells: np.ndarray, y_cells: np.ndarray, max_depth: int, seed: int) -> float:
    """Prequential bounded-observer MDL gain (Finzi et al. eq. 3) averaged over 10 orderings."""
    rng = np.random.default_rng(seed)
    n_obs = len(y_cells)
    eps = 1.0 / (n_obs + 2.0)
    gains = []
    for rep in range(10):
        perm = rng.permutation(n_obs)
        Xp, yp = X_cells[perm], y_cells[perm]
        tree_bits, marg_bits = [], []
        for t in range(max(6, n_splits_min := 6), n_obs):
            y_hist = yp[:t]
            p_m = float(np.clip((y_hist.sum() + 0.5) / (t + 1.0), eps, 1.0 - eps))
            yt = int(yp[t])
            marg_bits.append(-np.log2(p_m if yt == 1 else 1.0 - p_m))
            if len(np.unique(y_hist)) < 2:
                p_t = p_m
            else:
                clf = DecisionTreeClassifier(max_depth=max_depth, random_state=seed + rep)
                clf.fit(Xp[:t], y_hist)
                pr = clf.predict_proba(Xp[t : t + 1])[0]
                if len(clf.classes_) == 1:
                    p_t = float(clf.classes_[0])
                else:
                    p_t = float(pr[list(clf.classes_).index(1)])
                p_t = float(np.clip(p_t, eps, 1.0 - eps))
            tree_bits.append(-np.log2(p_t if yt == 1 else 1.0 - p_t))
        gains.append(float(np.mean(marg_bits) - np.mean(tree_bits)))
    return float(np.mean(gains))


def run_part_103a() -> dict:
    s101 = json.loads(SPIKE101_PATH.read_text())["datasets"]
    tasks_raw = json.loads((SPIKE101_RAW / "tasks.json").read_text())
    P6 = np.array([[(x >> b) & 1 for b in range(N_BITS)] for x in range(N_CELLS)], dtype=float)

    rows = {}
    for idx, ds in enumerate(DATASETS):
        split0 = tasks_raw[ds][0]
        obs_mask = split0["care"] | split0["held"]
        f_full = split0["f"]
        obs_indices = np.array([x for x in range(N_CELLS) if (obs_mask >> x) & 1], dtype=int)
        X_cells = P6[obs_indices]
        y_cells = np.array([(f_full >> int(x)) & 1 for x in obs_indices], dtype=int)

        epi_d2 = _cv_tree_epiplexity(X_cells, y_cells, max_depth=2, seed=10300 + idx)
        epi_d3 = _cv_tree_epiplexity(X_cells, y_cells, max_depth=3, seed=10350 + idx)
        preq_d2 = _prequential_tree_epiplexity(X_cells, y_cells, max_depth=2, seed=10400 + idx)

        occam_rows = json.loads((SPIKE101_RAW / f"occam_{ds}.json").read_text())
        margins = [float(np.mean([abs(2.0 * r["p"][x] - 1.0) for x in obs_indices])) for r in occam_rows if r.get("cost") is not None]
        raw_loaded = _load_raw_dataset(ds)
        raw_noise = _compute_raw_cell_noise(*raw_loaded) if raw_loaded is not None else None

        rows[ds] = {
            "d_graded_kernel": float(s101[ds]["d_graded_kernel"]),
            "agree_graded": float(s101[ds]["agree_graded"]),
            "agree_kernel": float(s101[ds]["agree_kernel"]),
            "mean_cost": float(s101[ds]["mean_cost"]),
            "n_observed_cells": int(len(obs_indices)),
            "circuit_consensus_margin": float(np.mean(margins)),
            "epi_d2": epi_d2,
            "epi_d3": epi_d3,
            "preq_d2_epiplexity_bits": float(preq_d2),
            "raw_cell_noise": raw_noise,
        }

    def _corr(xs, ys):
        rho, pr = spearmanr(xs, ys)
        r, pp = pearsonr(xs, ys)
        return {"n": len(xs), "spearman_rho": float(rho), "spearman_p": float(pr), "pearson_r": float(r), "pearson_p": float(pp)}

    dgk = [rows[d]["d_graded_kernel"] for d in DATASETS]
    epi2_ex = [rows[d]["epi_d2"]["epiplexity_excess_bits"] for d in DATASETS]
    epi3_ex = [rows[d]["epi_d3"]["epiplexity_excess_bits"] for d in DATASETS]
    preq2 = [rows[d]["preq_d2_epiplexity_bits"] for d in DATASETS]
    margin_vals = [rows[d]["circuit_consensus_margin"] for d in DATASETS]

    raw_avail = [d for d in DATASETS if rows[d]["raw_cell_noise"] is not None]
    raw_corrs = {}
    if len(raw_avail) >= 3:
        dgk_r = [rows[d]["d_graded_kernel"] for d in raw_avail]
        noise_ent = [rows[d]["raw_cell_noise"]["cell_noise_entropy_bits"] for d in raw_avail]
        bayes_err = [rows[d]["raw_cell_noise"]["cell_bayes_err"] for d in raw_avail]
        raw_corrs = {
            "available_datasets": raw_avail,
            "cell_noise_entropy_vs_dgk": _corr(noise_ent, dgk_r),
            "cell_bayes_err_vs_dgk": _corr(bayes_err, dgk_r),
        }

    corrs = {
        "epi_d2_excess_vs_dgk": _corr(epi2_ex, dgk),
        "epi_d3_excess_vs_dgk": _corr(epi3_ex, dgk),
        "preq_d2_vs_dgk": _corr(preq2, dgk),
        "circuit_margin_vs_dgk": _corr(margin_vals, dgk),
        "raw_noise": raw_corrs,
    }
    h103a1 = ("HELD" if (raw_corrs and raw_corrs["cell_noise_entropy_vs_dgk"]["spearman_rho"] <= -0.5) else "BROKEN")
    h103a2 = ("HELD" if corrs["epi_d2_excess_vs_dgk"]["spearman_rho"] >= 0.5 else "BROKEN")
    return {"datasets": rows, "correlations": corrs, "verdicts": {"H103A.1": h103a1, "H103A.2": h103a2}}


def _spectral_ghost_pmi(Dl: np.ndarray, pi: np.ndarray) -> np.ndarray:
    """Symmetrized centered PMI / Spectral Ghost operator (Dai, Li & Schuurmans 2026)."""
    L, m = Dl.shape
    P = np.zeros((m, m))
    for a in range(L):
        for q in range(m):
            P[q, Dl[a, q]] += 1.0 / L
    w = np.sqrt(pi)
    K_pmi = (w[:, None] * P) / np.maximum(w[None, :], 1e-12)
    Pperp = GN.centred_projector(pi)
    return GN._sym_centre(K_pmi, Pperp)


def _select_automata(n_select: int = 6) -> list[dict]:
    pool = S81.build_pool()
    chosen = []
    for i, A in enumerate(pool):
        if A["kind"] not in ("mixed", "free"):
            continue
        D, O = np.array(A["D"]), np.array(A["O"], float)
        Dl = np.vstack([D, np.arange(D.shape[1])[None]])
        L, m = Dl.shape
        if m < 6:
            continue
        pi = S81.visit_dist(Dl, A["s0"], np.ones(L) / L, T=30, burn=5)
        if pi.min() < 0.015:
            continue
        ops = MP.master_operators(Dl, O, pi)
        if np.linalg.norm(ops["Wc"]) < 0.05 or np.linalg.norm(ops["Wo"]) < 0.05:
            continue
        chosen.append({"id": int(i), "kind": A["kind"], "m": int(m), "L": int(L), "s0": int(A["s0"]),
                       "Dl": Dl.tolist(), "O": O.tolist(), "pi": pi.tolist()})
        if len(chosen) >= n_select:
            break
    return chosen


def _extract_hidden_and_jacobian_grams(mdl, Dl: np.ndarray, O: np.ndarray, s0: int,
                                        m: int, pi: np.ndarray, seed: int) -> tuple[np.ndarray, np.ndarray]:
    import torch
    mdl.eval()
    Xv, _, ST = MP.fast_sample(Dl, O, s0, 240, MP.SEQ_LEN, np.random.default_rng(seed + 2_000_000))
    with torch.enable_grad():
        h = mdl.hidden(Xv, noise=False).detach().requires_grad_(True)
        logits = mdl.h(h).squeeze(-1)
        grads = torch.autograd.grad(logits.sum(), h)[0].detach().numpy()
    H_np = h.detach().numpy()

    flatH = H_np[:, MP.BURN:].reshape(-1, H_np.shape[-1])
    flatJ = grads[:, MP.BURN:].reshape(-1, grads.shape[-1])
    flatL = ST[:, MP.BURN:].ravel()

    Ce = np.stack([flatH[flatL == q].mean(0) if (flatL == q).any() else np.zeros(flatH.shape[1]) for q in range(m)])
    Je = np.stack([flatJ[flatL == q].mean(0) if (flatL == q).any() else np.zeros(flatJ.shape[1]) for q in range(m)])

    W = np.sqrt(pi)
    Pperp = GN.centred_projector(pi)

    def _to_centered_gram(E: np.ndarray) -> np.ndarray:
        mu = (pi[:, None] * E).sum(0)
        X = W[:, None] * (E - mu)
        return GN._sym_centre(X @ X.T, Pperp)

    return _to_centered_gram(Ce), _to_centered_gram(Je)


def run_part_103b(n_seeds: int = 5, train_steps: int = 1200, null_draws: int = 2000) -> dict:
    import torch
    torch.set_num_threads(1)
    nn = torch.nn

    automata = _select_automata(6)
    per_aut = []
    gh_pc_all, gj_pc_all, ghost_pc_all = [], [], []
    gh_wcwo_all, gj_wcwo_all, gj_wo_all = [], [], []
    cross_seed_h, cross_seed_j = [], []
    ghost_wcwo_all, ghost_g_all = [], []
    ghost_p_n1, ghost_p_n6 = [], []
    cross_j_p_n0, cross_j_p_n1, cross_j_p_n2, cross_j_p_n6 = [], [], [], []
    gj_wo_p_n1, gj_wo_p_n6 = [], []

    for aut in automata:
        aid = aut["id"]
        Dl = np.array(aut["Dl"], int)
        O = np.array(aut["O"], float)
        pi = np.array(aut["pi"], float)
        L, m, s0 = aut["L"], aut["m"], aut["s0"]
        Pperp = GN.centred_projector(pi)
        ops = MP.master_operators(Dl, O, pi)
        K_pmi = _spectral_ghost_pmi(Dl, pi)

        cands = {
            "WcWo": ops["WcWo_noheat"],
            "Wo": ops["Wo"],
            "Wc": ops["Wc"],
            "G": ops["G"],
            "Pc": Pperp,
            "Ghost_PMI": K_pmi,
        }
        cand_agree = GN.candidate_agreement(cands, pi)

        # Spectral Ghost against ALL nulls N0-N6
        rng_ghost = np.random.default_rng(103_700 + aid)
        cos_ghost_wcwo = GN.cos(K_pmi, GN._sym_centre(ops["WcWo_noheat"], Pperp))
        cos_ghost_g = GN.cos(K_pmi, GN._sym_centre(ops["G"], Pperp))
        cos_ghost_pc = GN.cos(K_pmi, Pperp)
        ghost_nulls = {}
        for nk in GN.NULLS:
            draws = GN.null_draws(K_pmi, pi, nk, draws=null_draws, rng=rng_ghost)
            ghost_nulls[f"{nk}_vs_G"] = GN.summarise(cos_ghost_g, draws)
        ghost_wcwo_all.append(cos_ghost_wcwo)
        ghost_g_all.append(cos_ghost_g)
        ghost_pc_all.append(cos_ghost_pc)
        ghost_p_n1.append(ghost_nulls["N1_vs_G"]["p_upper"])
        ghost_p_n6.append(ghost_nulls["N6_vs_G"]["p_upper"])

        seed_Gh, seed_Gj, fits = [], [], []
        for si in range(n_seeds):
            seed = 103_100 + 20 * aid + si
            torch.manual_seed(seed)
            rng_tr = np.random.default_rng(seed)
            mdl = MP.make_neural_model("gru_mlp", L, 1)
            opt = torch.optim.AdamW(mdl.parameters(), lr=0.004, weight_decay=0.0)
            sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, train_steps)
            for _ in range(train_steps):
                X, Y, _ = MP.fast_sample(Dl, O, s0, MP.BATCH, MP.SEQ_LEN, rng_tr)
                loss = nn.functional.binary_cross_entropy_with_logits(mdl(X, noise=False), Y)
                opt.zero_grad()
                loss.backward()
                opt.step()
                sch.step()
            mdl.eval()
            with torch.no_grad():
                Xv, Yv, _ = MP.fast_sample(Dl, O, s0, 300, 60, np.random.default_rng(seed + 1_000_000))
                fit = float(((mdl(Xv, noise=False) > 0).float() == Yv).float().mean())
            Gh, Gj = _extract_hidden_and_jacobian_grams(mdl, Dl, O, s0, m, pi, seed)
            fits.append(fit)
            seed_Gh.append(Gh)
            seed_Gj.append(Gj)
            gh_pc_all.append(GN.cos(Gh, Pperp))
            gj_pc_all.append(GN.cos(Gj, Pperp))
            gh_wcwo_all.append(GN.cos(Gh, GN._sym_centre(ops["WcWo_noheat"], Pperp)))
            gj_wcwo_all.append(GN.cos(Gj, GN._sym_centre(ops["WcWo_noheat"], Pperp)))
            gj_wo_all.append(GN.cos(Gj, GN._sym_centre(ops["Wo"], Pperp)))

        # Cross-seed alignment & mean Jacobian Gram N0-N6 calibration
        cs_h = [GN.cos(seed_Gh[i], seed_Gh[j]) for i in range(n_seeds) for j in range(i + 1, n_seeds)]
        cs_j = [GN.cos(seed_Gj[i], seed_Gj[j]) for i in range(n_seeds) for j in range(i + 1, n_seeds)]
        cross_seed_h.extend(cs_h)
        cross_seed_j.extend(cs_j)

        mean_Gj = np.mean(seed_Gj, axis=0)
        mean_Gh = np.mean(seed_Gh, axis=0)
        rng_j = np.random.default_rng(103_900 + aid)
        cs_j_med = float(np.median(cs_j))
        wo_c = GN._sym_centre(ops["Wo"], Pperp)
        gj_wo_obs = GN.cos(mean_Gj, wo_c)
        j_nulls = {}
        j_wo_nulls = {}
        for nk in GN.NULLS:
            dr = GN.null_draws(mean_Gj, pi, nk, draws=null_draws, rng=rng_j)
            j_nulls[nk] = GN.summarise(cs_j_med, dr)
            j_wo_nulls[nk] = GN.summarise(gj_wo_obs, dr)
        cross_j_p_n0.append(j_nulls["N0"]["p_upper"])
        cross_j_p_n1.append(j_nulls["N1"]["p_upper"])
        cross_j_p_n2.append(j_nulls["N2"]["p_upper"])
        cross_j_p_n6.append(j_nulls["N6"]["p_upper"])
        gj_wo_p_n1.append(j_wo_nulls["N1"]["p_upper"])
        gj_wo_p_n6.append(j_wo_nulls["N6"]["p_upper"])

        per_aut.append({
            "id": aid, "kind": aut["kind"], "m": m, "L": L,
            "mean_fit": float(np.mean(fits)), "min_fit": float(np.min(fits)),
            "cos_Gh_Pc_median": float(np.median([GN.cos(g, Pperp) for g in seed_Gh])),
            "cos_Gj_Pc_median": float(np.median([GN.cos(g, Pperp) for g in seed_Gj])),
            "cos_Gh_WcWo_median": float(np.median([GN.cos(g, GN._sym_centre(ops["WcWo_noheat"], Pperp)) for g in seed_Gh])),
            "cos_Gj_WcWo_median": float(np.median([GN.cos(g, GN._sym_centre(ops["WcWo_noheat"], Pperp)) for g in seed_Gj])),
            "cos_Gj_Wo_median": float(np.median([GN.cos(g, wo_c) for g in seed_Gj])),
            "cross_seed_Gh_median": float(np.median(cs_h)),
            "cross_seed_Gj_median": cs_j_med,
            "cross_seed_Gj_nulls": j_nulls,
            "mean_Gj_Wo_nulls": j_wo_nulls,
            "candidate_agreement": cand_agree,
            "spectral_ghost_cos_G": float(cos_ghost_g),
            "spectral_ghost_cos_WcWo": float(cos_ghost_wcwo),
            "spectral_ghost_cos_Pc": float(cos_ghost_pc),
            "spectral_ghost_nulls": ghost_nulls,
            "mean_Gh_cos_mean_Gj": float(GN.cos(mean_Gh, mean_Gj)),
        })

    med_gh_pc = float(np.median(gh_pc_all))
    med_gj_pc = float(np.median(gj_pc_all))
    h103b1 = "HELD" if (med_gh_pc - med_gj_pc) >= 0.05 else "BROKEN"
    h103b2 = "HELD" if (np.median(cross_j_p_n1) <= 0.01 and np.median(cross_j_p_n6) <= 0.01) else "BROKEN"
    ghost_vs_null = (np.median(ghost_p_n1) <= 0.05 and np.median(ghost_p_n6) <= 0.05 and float(np.median(ghost_pc_all)) < 0.80)
    h103b3 = "HELD" if ghost_vs_null else "BROKEN"

    return {
        "n_automata": len(automata),
        "n_seeds": n_seeds,
        "null_draws": null_draws,
        "summary": {
            "median_cos_Gh_Pc": med_gh_pc,
            "median_cos_Gj_Pc": med_gj_pc,
            "pc_reduction": float(med_gh_pc - med_gj_pc),
            "median_cos_Gh_WcWo": float(np.median(gh_wcwo_all)),
            "median_cos_Gj_WcWo": float(np.median(gj_wcwo_all)),
            "median_cos_Gj_Wo": float(np.median(gj_wo_all)),
            "median_cross_seed_Gh": float(np.median(cross_seed_h)),
            "median_cross_seed_Gj": float(np.median(cross_seed_j)),
            "median_cross_seed_Gj_p_upper": {
                "N0": float(np.median(cross_j_p_n0)),
                "N1": float(np.median(cross_j_p_n1)),
                "N2": float(np.median(cross_j_p_n2)),
                "N6": float(np.median(cross_j_p_n6)),
            },
            "median_Gj_Wo_p_upper": {
                "N1": float(np.median(gj_wo_p_n1)),
                "N6": float(np.median(gj_wo_p_n6)),
            },
            "median_spectral_ghost_cos_G": float(np.median(ghost_g_all)),
            "median_spectral_ghost_cos_WcWo": float(np.median(ghost_wcwo_all)),
            "median_spectral_ghost_cos_Pc": float(np.median(ghost_pc_all)),
            "median_spectral_ghost_p_upper": {
                "N1": float(np.median(ghost_p_n1)),
                "N6": float(np.median(ghost_p_n6)),
            },
        },
        "verdicts": {"H103B.1": h103b1, "H103B.2": h103b2, "H103B.3": h103b3},
        "automata": per_aut,
    }


def main(argv: list[str] | None = None) -> int:
    _ = argv
    part_a = run_part_103a()
    part_b = run_part_103b()
    out = {"spike": 103, "part_103a": part_a, "part_103b": part_b}
    RESULTS.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Spike 103A verdicts:", part_a["verdicts"], "corrs:", {k: v for k, v in part_a["correlations"].items() if k != "raw_noise"})
    if part_a["correlations"]["raw_noise"]:
        rn = part_a["correlations"]["raw_noise"]
        print("Spike 103A raw_noise:", rn["available_datasets"], rn["cell_noise_entropy_vs_dgk"])
    print("Spike 103B verdicts:", part_b["verdicts"])
    print("Spike 103B summary:", json.dumps(part_b["summary"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
