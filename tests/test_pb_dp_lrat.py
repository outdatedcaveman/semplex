"""Polynomial suffix-DP BDD PB->CNF encoding & pure-kernel LRAT scaling (Q-LRAT-PB)."""

from __future__ import annotations

import os
import subprocess
import tempfile
import time

import pytest

from cerp import lean_bridge, sat

try:
    lean_bridge.lean_binary()
    HAS_LEAN = True
except lean_bridge.LeanUnavailable:
    HAS_LEAN = False


def _parity_tnet(n: int):
    """Exact (n+1)-node linear-threshold parity circuit over x0..x_{n-1}."""
    vs = [f"x{i}" for i in range(n)]
    nodes = []
    for k in range(1, n + 1):
        nodes.append({"id": f"s{k}", "in": list(vs), "w": [1] * n, "t": k})
    out_w = [1 if (k % 2 == 1) else -1 for k in range(1, n + 1)]
    nodes.append({"id": "out", "in": [f"s{k}" for k in range(1, n + 1)], "w": out_w, "t": 1})
    net = {"inputs": vs, "nodes": nodes, "output": "out"}
    expr = ["var", vs[0]]
    for v in vs[1:]:
        expr = ["xor", expr, ["var", v]]
    return vs, net, {"kind": "expr", "body": expr}


def _eval_tnet_py(net, env):
    vals = dict(env)
    for nd in net["nodes"]:
        total = sum(w * vals[src] for src, w in zip(nd["in"], nd["w"]))
        vals[nd["id"]] = 1 if total >= nd["t"] else 0
    return vals[net["output"]]


def test_dp_encoding_shrinks_xor4_and_xor5_dramatically():
    vs4, net4, ref4 = _parity_tnet(4)
    tns4 = sat._tnet_to_indexed_nodes(net4, vs4)
    nv_s4, cls_s4 = sat._lean_tnet_miter(vs4, tns4, ref4["body"])
    nv_d4, cls_d4 = sat._lean_tnet_miter_dp(vs4, tns4, ref4["body"])
    assert len(cls_d4) < len(cls_s4) * 0.6, (len(cls_d4), len(cls_s4))
    assert nv_d4 < nv_s4

    # Sanity-check Python circuit semantics on all 2^4 inputs
    for mask in range(16):
        env = {vs4[i]: (mask >> i) & 1 for i in range(4)}
        assert _eval_tnet_py(net4, env) == (bin(mask).count("1") % 2)

    vs5, net5, ref5 = _parity_tnet(5)
    tns5 = sat._tnet_to_indexed_nodes(net5, vs5)
    _, cls_s5 = sat._lean_tnet_miter(vs5, tns5, ref5["body"])
    _, cls_d5 = sat._lean_tnet_miter_dp(vs5, tns5, ref5["body"])
    assert len(cls_d5) < len(cls_s5) * 0.5, (len(cls_d5), len(cls_s5))


def test_dp_cnf_matches_lean_exactly():
    if not HAS_LEAN:
        pytest.skip("Lean 4 not available")
    vs, net, ref = _parity_tnet(4)
    tns = sat._tnet_to_indexed_nodes(net, vs)
    _, py_cls = sat._lean_tnet_miter_dp(vs, tns, ref["body"])

    with tempfile.TemporaryDirectory() as d:
        from pathlib import Path
        out = Path(d)
        lib = lean_bridge._library(out / "cerp_build")
        src = (
            "import Cerp\nopen Cerp\n"
            f"def tns : List TNode := {lean_bridge.tnet_to_lean(net, vs)}\n"
            f"def eSpec : Expr := {lean_bridge.expr_to_lean(ref['body'], vs)}\n"
            "#eval IO.println (repr (tseitinTNetMiterDP 4 tns eSpec))\n"
        )
        f = out / "Check.lean"
        f.write_text(src)
        env = {**os.environ, "LEAN_PATH": str(lib)}
        tc = lean_bridge.LEAN_DIR / "lean-toolchain"
        if tc.exists() and "ELAN_TOOLCHAIN" not in env:
            env["ELAN_TOOLCHAIN"] = tc.read_text().strip()
        p = subprocess.run([lean_bridge.lean_binary(), str(f)], capture_output=True, text=True, env=env, timeout=120)
        assert p.returncode == 0, p.stdout + p.stderr
        lean_repr = p.stdout.strip().replace("\n", "")
        py_repr = "[" + ", ".join("[" + ", ".join(str(x) for x in c) + "]" for c in py_cls) + "]"
        assert lean_repr.replace(" ", "") == py_repr.replace(" ", "")


@pytest.mark.lean
def test_xor4_dp_lrat_pure_kernel_no_native_decide():
    """Headline Q-LRAT-PB benchmark: xor4 ThresholdNet proved via pure-kernel `by decide`
    (NO native_decide / NO Lean.ofReduceBool), strictly ALLOWED_AXIOMS."""
    if not HAS_LEAN:
        pytest.skip("Lean 4 not available")
    vs, net, ref = _parity_tnet(4)
    status, lrat_steps, _ = sat.prove_tnet_equivalence_lrat(net, ref, vs, encoding="dp")
    assert status == "unsat" and lrat_steps

    t0 = time.perf_counter()
    chk, _ = lean_bridge.verify_threshold_net_equiv(
        net, ref, vs, lrat_steps=lrat_steps, name="t_xor4_dp_kernel", native=False, encoding="dp"
    )
    dt = time.perf_counter() - t0
    assert chk.ok, chk.log
    assert set(chk.axioms) <= lean_bridge.ALLOWED_AXIOMS
    assert "Lean.ofReduceBool" not in chk.axioms
    assert "sorryAx" not in chk.axioms
    # Measured standalone 18-44s (Windows Lean 4.12.0); 155s once under heavy concurrent
    # load. The bound guards against regressions to the >900s Shannon replay, not jitter.
    assert dt < 180.0, f"xor4 pure-kernel DP LRAT took {dt:.1f}s"

    # Negative check: perturbed threshold must yield a concrete counterexample
    bad = {"inputs": list(net["inputs"]), "nodes": [dict(nd) for nd in net["nodes"]], "output": net["output"]}
    bad["nodes"][-1]["t"] = int(bad["nodes"][-1]["t"]) + 2
    bad_status, ce, _ = sat.prove_tnet_equivalence_lrat(bad, ref, vs, encoding="dp")
    assert bad_status == "sat" and isinstance(ce, dict)


def _check_lrat_independent(clauses, steps):
    """Independent (test-local) LRAT checker: each lemma must be RUP using ONLY its
    hinted clause IDs (order-tolerant fixpoint propagation, hence sound), and the
    proof must end in the empty clause."""
    db = [list(c) for c in clauses]
    for clause, hints in steps:
        false_lits = set(clause)
        conflict = False
        changed = True
        while changed and not conflict:
            changed = False
            for cid in hints:
                if cid >= len(db):
                    return False
                rem = [l for l in db[cid] if l not in false_lits]
                if not rem:
                    conflict = True
                    break
                if len(rem) == 1 and -rem[0] not in false_lits:
                    false_lits.add(-rem[0])
                    changed = True
        if not conflict:
            return False
        db.append(list(clause))
    return bool(steps) and list(steps[-1][0]) == []


def test_xor6_dp_cnf_shrinkage_and_lrat_soundness():
    """6-variable parity ThresholdNet: DP shrinks 2251 -> 318 clauses (0.14x),
    produces a valid UNSAT LRAT proof in seconds. Pure-kernel Lean `by decide`
    (native=False, ALLOWED_AXIOMS only, ZERO Lean.ofReduceBool) was measured at
    285.05s on Windows Lean 4.12.0, so pytest verifies the fast Python/LRAT side here."""
    vs6, net6, ref6 = _parity_tnet(6)
    tns6 = sat._tnet_to_indexed_nodes(net6, vs6)
    nv_s6, cls_s6 = sat._lean_tnet_miter(vs6, tns6, ref6["body"])
    nv_d6, cls_d6 = sat._lean_tnet_miter_dp(vs6, tns6, ref6["body"])
    assert len(cls_d6) < len(cls_s6) * 0.20, (len(cls_d6), len(cls_s6))
    assert nv_d6 < nv_s6

    status, lrat_steps, _ = sat.prove_tnet_equivalence_lrat(net6, ref6, vs6, encoding="dp")
    assert status == "unsat" and len(lrat_steps) > 0
    assert _check_lrat_independent(cls_d6, lrat_steps) is True
    # Negative control: dropping every hint of the final step must break the proof.
    broken = list(lrat_steps[:-1]) + [(lrat_steps[-1][0], [])]
    assert _check_lrat_independent(cls_d6, broken) is False
