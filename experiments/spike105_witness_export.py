"""Export complete Spike 105 SAT witnesses without modifying frozen Spike 101 artifacts.

Run from the repository root:
    python -m experiments.spike105_witness_export --dataset wine --splits 40

Writes only to experiments/results/spike105_raw/. The rand_obj sequence is a
sampling mechanism, not a uniform distribution over satisfying circuits.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import platform
import time

import numpy as np
import scipy
import ortools

from cerp import kernel, netsolve
from experiments import spike101

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike105_raw"
N_BITS = 6
N_CELLS = 1 << N_BITS
DEFAULT_DATASETS = ("breast_cancer", "wine", "digits", "diabetes", "credit_g", "pima")


def evaluate_artifact(artifact: dict) -> np.ndarray:
    P = spike101.P
    return np.asarray([
        kernel.evaluate(artifact, {f"x{i}": int(P[x, i]) for i in range(N_BITS)})
        for x in range(N_CELLS)
    ], dtype=bool)


def export_split(dataset: str, split_index: int, task: dict,
                 samples: int = 100, W: int = 4, compile_seconds: float = 60.0,
                 sample_seconds: float = 10.0) -> dict:
    f, care = int(task["f"]), int(task["care"])
    started = time.time()
    compiled = netsolve.compile_partial(
        f, N_BITS, care, W=W, time_limit=compile_seconds, workers=1
    )
    row = {
        "dataset": dataset,
        "split_index": int(split_index),
        "f": f,
        "care": care,
        "held": int(task["held"]),
        "compile": {
            "status": compiled.get("status"),
            "cost": compiled.get("cost"),
            "lower_bound": compiled.get("lower_bound"),
            "certified_minimal": compiled.get("certified_minimal"),
            "cert_kind": compiled.get("cert_kind"),
            "certs": compiled.get("certs", {}),
            "cost3_status": compiled.get("cost3_status"),
            "seconds": compiled.get("seconds"),
            "W": W,
            "time_limit": compile_seconds,
            "workers": 1,
        },
        "compile_artifact": compiled.get("artifact"),
        "compile_artifact_care_verified": False,
        "witness_samples": [],
    }
    if compiled.get("status") != "sat" or compiled.get("cost") is None:
        row["elapsed_seconds"] = time.time() - started
        return row

    cost = int(compiled["cost"])
    if compiled.get("artifact") is not None:
        initial_pred = evaluate_artifact(compiled["artifact"])
        row["compile_artifact_care_verified"] = bool(np.array_equal(initial_pred[care_mask], expected[care_mask]))
    width = 0 if cost == 1 else cost - 1
    spec = netsolve.layered(N_BITS, [] if width == 0 else [width])
    expected = np.asarray([(f >> x) & 1 for x in range(N_CELLS)], dtype=bool)
    care_mask = np.asarray([(care >> x) & 1 for x in range(N_CELLS)], dtype=bool)
    for seed in range(samples):
        st, artifact = netsolve.solve(
            f & care, N_BITS, spec, W=W, care=care,
            time_limit=sample_seconds, rand_obj=seed, workers=1,
        )
        item = {
            "rand_obj_seed": seed,
            "status": st,
            "solver": {"W": W, "time_limit": sample_seconds, "workers": 1,
                       "objective": "random integer linear objective; coefficients sampled in [-5,5]"},
            "artifact": artifact,
            "care_verified": False,
        }
        if artifact is not None:
            pred = evaluate_artifact(artifact)
            item["care_verified"] = bool(np.array_equal(pred[care_mask], expected[care_mask]))
            item["prediction_mask"] = sum(int(v) << i for i, v in enumerate(pred))
        row["witness_samples"].append(item)
    row["elapsed_seconds"] = time.time() - started
    row["n_verified_witnesses"] = sum(
        bool(w["care_verified"]) for w in row["witness_samples"]
    )
    return row


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", choices=DEFAULT_DATASETS, default=None)
    parser.add_argument("--splits", type=int, default=40)
    parser.add_argument("--samples", type=int, default=100)
    parser.add_argument("--compile-seconds", type=float, default=60.0)
    parser.add_argument("--sample-seconds", type=float, default=10.0)
    args = parser.parse_args()
    tasks = spike101.tasks()
    datasets = (args.dataset,) if args.dataset else DEFAULT_DATASETS
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {
        "git_branch_expected": "chatgpt/spike105-margin-law",
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "ortools": ortools.__version__,
        "samples_per_split": args.samples,
        "splits_requested": args.splits,
        "datasets": {},
        "sampling_warning": "rand_obj induces a solver-dependent prior, not uniform SAT sampling",
    }
    for dataset in datasets:
        rows = [
            export_split(dataset, i, task, args.samples,
                         compile_seconds=args.compile_seconds,
                         sample_seconds=args.sample_seconds)
            for i, task in enumerate(tasks[dataset][:args.splits])
        ]
        payload = json.dumps(rows, sort_keys=True, separators=(",", ":"))
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        path = OUT / f"witnesses_{dataset}.json"
        path.write_text(json.dumps(rows, indent=2), encoding="utf-8")
        manifest["datasets"][dataset] = {
            "splits": len(rows),
            "verified_witnesses": sum(r.get("n_verified_witnesses", 0) for r in rows),
            "artifact_sha256": digest,
            "file": path.name,
        }
        print(dataset, manifest["datasets"][dataset], flush=True)
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
