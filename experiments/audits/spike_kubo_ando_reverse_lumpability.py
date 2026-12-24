"""CPU audit spike: Kubo-Ando geometric mean, reverse-lumpability, and Blackwell order."""
from __future__ import annotations

import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cerp.kubo_ando import (
    blackwell_incomparability_witness,
    reverse_lumpability_obstruction_witness,
    verify_tensor_congruence_equivariance,
)


def main() -> int:
    t0 = time.perf_counter()
    rng = np.random.default_rng(20261224)

    # 1. Tensor congruence equivariance across 5 random non-orthogonal invertible S
    congruence_rows = []
    for seed in range(5):
        r = np.random.default_rng(100 + seed)
        A = r.normal(size=(4, 4))
        B = r.normal(size=(4, 4))
        W_c = A @ A.T + 0.5 * np.eye(4)
        W_o = B @ B.T + 0.5 * np.eye(4)
        S = np.eye(4) + 0.45 * r.normal(size=(4, 4))
        # Ensure well-conditioned non-orthogonal S
        while np.linalg.cond(S) > 10.0:
            S = np.eye(4) + 0.3 * r.normal(size=(4, 4))
        congruence_rows.append(verify_tensor_congruence_equivariance(W_c, W_o, S))

    # 2. Reverse-lumpability obstruction witness
    lump = reverse_lumpability_obstruction_witness(horizon=8)

    # 3. Blackwell incomparability witness
    bw = blackwell_incomparability_witness(p_bsc=0.2, e_bec=0.6)

    out = {
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 2),
        "congruence_5seed": {
            "max_kubo_ando_covariant_rel_err": max(x["kubo_ando_covariant_rel_err"] for x in congruence_rows),
            "min_gram_sum_covariant_rel_err": min(x["gram_sum_covariant_rel_err"] for x in congruence_rows),
            "min_gram_sum_contravariant_rel_err": min(x["gram_sum_contravariant_rel_err"] for x in congruence_rows),
            "max_hankel_spectrum_rel_err": max(x["hankel_spectrum_rel_err"] for x in congruence_rows),
            "min_orthogonality_defect": min(x["orthogonality_defect"] for x in congruence_rows),
        },
        "reverse_lumpability": {k: asdict(v) for k, v in lump.items()},
        "blackwell": bw,
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
