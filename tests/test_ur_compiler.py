"""Tests for cerp.ur_compiler (compositional C4 profile-factorization + unified F0/LTS/Causal)."""

import math
import random

from cerp import kernel, ur_compiler
from cerp.epistemics.bayesnet import Structure, em_fit
from cerp.substrates import evaluate_circuit


def test_compositional_parity_n8():
    vars8 = [f"x{i}" for i in range(8)]
    parity = lambda env: sum(env[v] for v in vars8) & 1
    res = ur_compiler.compile_profile_factored(vars8, parity, max_leaf=4)
    assert res["decomposed"] is True
    assert res["profile_rank"] == 1
    assert res["atlas_min_neurons"] is not None
    assert res["circuit"] is not None
    assert res["threshold_net"] is not None
    assert len(res["threshold_net"]["nodes"]) <= res["atlas_min_neurons"]
    assert "gates" in res["circuit_cost"] and "depth" in res["circuit_cost"]
    # Verify exact extensional agreement on all 256 inputs for expr, DAG circuit, and threshold_net
    body = res["expr"]["body"]
    circ = res["circuit"]["body"]
    tnet = res["threshold_net"]
    for m in range(256):
        env = {vars8[j]: (m >> j) & 1 for j in range(8)}
        benv = {k: bool(v) for k, v in env.items()}
        expected = parity(env)
        assert int(bool(kernel._eval_expr(body, benv))) == expected
        assert evaluate_circuit(circ, env) == expected
        assert ur_compiler.eval_threshold_net(tnet, env) == expected


def test_compositional_hierarchical_threshold_n8():
    vars8 = [f"x{i}" for i in range(8)]
    # (x0+x1+x2+x3 >= 2) XOR (x4+x5+x6+x7 >= 3) -> rank 1 across (x0..x3, x4..x7)
    fn = lambda env: int((sum(env[f"x{i}"] for i in range(4)) >= 2) ^ (sum(env[f"x{i}"] for i in range(4, 8)) >= 3))
    out = ur_compiler.compile_unified({"kind": "f0", "vars": vars8, "fn": fn, "name": "hier_n8"})
    assert out["validation_errors"] == []
    res = out["compiled"]
    assert res["decomposed"] is True
    assert res["profile_rank"] == 1
    body = res["expr"]["body"]
    for m in range(256):
        env = {vars8[j]: (m >> j) & 1 for j in range(8)}
        benv = {k: bool(v) for k, v in env.items()}
        assert int(bool(kernel._eval_expr(body, benv))) == fn(env)


def test_unified_lts_compilation():
    # 3-state mod-3 counter with action 0=stay, 1=inc, output=1 iff next_state == 0
    states = ["S0", "S1", "S2"]
    actions = ["stay", "inc"]
    transitions = {
        ("S0", "stay"): ("S0", 1), ("S0", "inc"): ("S1", 0),
        ("S1", "stay"): ("S1", 0), ("S1", "inc"): ("S2", 0),
        ("S2", "stay"): ("S2", 0), ("S2", "inc"): ("S0", 1),
    }
    out = ur_compiler.compile_unified({"kind": "lts", "states": states, "actions": actions, "transitions": transitions})
    assert out["validation_errors"] == []
    assert set(out["compiled_outputs"].keys()) == {"next_s0", "next_s1", "out"}
    # Check compiled step-circuit matches transition table
    for si, s in enumerate(states):
        for ai, a in enumerate(actions):
            ns, ob = transitions[(s, a)]
            ns_i = states.index(ns)
            benv = {"s0": bool(si & 1), "s1": bool((si >> 1) & 1), "a0": bool(ai & 1)}
            got_ns0 = int(bool(kernel._eval_expr(out["compiled_outputs"]["next_s0"]["expr"]["body"], benv)))
            got_ns1 = int(bool(kernel._eval_expr(out["compiled_outputs"]["next_s1"]["expr"]["body"], benv)))
            got_out = int(bool(kernel._eval_expr(out["compiled_outputs"]["out"]["expr"]["body"], benv)))
            assert (got_ns0 + 2 * got_ns1) == ns_i
            assert got_out == ob


def test_unified_causal_compilation():
    from collections import Counter
    s = Structure(name="toy", observables=("X", "Y"), latents=(), parents={"X": (), "Y": ("X",)})
    data = {(): Counter([(0, 0), (0, 0), (1, 1), (1, 1)])}
    params, _ = em_fit(s, data, random.Random(0), restarts=1, iters=20)
    out = ur_compiler.compile_unified({"kind": "causal", "structure": s, "params": params, "target": "Y"})
    assert out["validation_errors"] == []
    assert out["recheck"][1][1] == "verified"


def test_unified_stochastic_lts_compilation():
    states = ["S0", "S1"]
    actions = ["a0", "a1"]
    transitions = {
        ("S0", "a0"): {("S0", 0): 0.9, ("S1", 1): 0.1},
        ("S0", "a1"): {("S1", 1): 0.85, ("S0", 0): 0.15},
        ("S1", "a0"): {("S1", 1): 0.95, ("S0", 0): 0.05},
        ("S1", "a1"): {("S0", 0): 0.8, ("S1", 1): 0.2},
    }
    out = ur_compiler.compile_unified({
        "kind": "stochastic_lts",
        "states": states,
        "actions": actions,
        "transitions": transitions,
        "horizon": 3,
    })
    assert out["validation_errors"] == []
    assert abs(out["eps_bound"] - 0.2) < 1e-9
    assert abs(out["horizon_eps_bound"] - 0.6) < 1e-9
    benv_01 = {"s0": False, "a0": True}
    assert int(bool(kernel._eval_expr(out["compiled_outputs"]["next_s0"]["expr"]["body"], benv_01))) == 1
    assert int(bool(kernel._eval_expr(out["compiled_outputs"]["out"]["expr"]["body"], benv_01))) == 1


def test_unified_continuous_compilation():
    # 2D continuous indicator: x0 + x1 >= 1.0, quantized at 3 bits per coord (6 Boolean vars)
    out = ur_compiler.compile_unified({
        "kind": "continuous",
        "dim": 2,
        "bits_per_coord": 3,
        "fn": lambda xs: xs[0] + xs[1],
        "threshold": 1.0,
        "lipschitz": 1.0,
        "name": "halfspace_2d",
    })
    assert out["validation_errors"] == []
    # grid spacing 1/7 at 3 bits; nearest-point rounding moves a coordinate by at most 1/14
    assert abs(out["coord_eps"] - 1 / 14) < 1e-12
    assert abs(out["eps_bound"] - math.sqrt(2) / 14) < 1e-12   # L = 1, d = 2
    comp = out["compiled"]
    assert comp["circuit"] is not None
    # Check origin (0, 0) -> 0 and (1, 1) -> 1
    zeros = {v: 0 for v in comp["vars"]}
    ones = {v: 1 for v in comp["vars"]}
    assert evaluate_circuit(comp["circuit"]["body"], zeros) == 0
    assert evaluate_circuit(comp["circuit"]["body"], ones) == 1

    # Adaptive Lipschitz subdivision should agree with uniform and use fewer than 64 fn evals
    out_ad = ur_compiler.compile_unified({
        "kind": "continuous",
        "dim": 2,
        "bits_per_coord": 3,
        "fn": lambda xs: xs[0] + xs[1],
        "threshold": 1.0,
        "lipschitz": math.sqrt(2.0),
        "adaptive": True,
        "name": "halfspace_2d_ad",
    })
    assert out_ad["validation_errors"] == []
    assert out_ad["adaptive"] is True
    assert out_ad["fn_evals"] < 64
    assert evaluate_circuit(out_ad["compiled"]["circuit"]["body"], zeros) == 0
    assert evaluate_circuit(out_ad["compiled"]["circuit"]["body"], ones) == 1


def test_large_n16_factored_with_cegar_and_soundness():
    vs = [f"x{i}" for i in range(16)]
    # Depends on all variables with low split rank (rank = 1 between x0..x7 and x8..x15):
    # left block = parity(x0..x3) & (x4 | x5 | x6 | x7), right block = parity(x8..x11) ^ (x12 & x13 & x14 & x15)
    def left_expr():
        p = ["xor", ["xor", ["var", "x0"], ["var", "x1"]], ["xor", ["var", "x2"], ["var", "x3"]]]
        o = ["or", ["or", ["var", "x4"], ["var", "x5"]], ["or", ["var", "x6"], ["var", "x7"]]]
        return ["and", p, o]

    def right_expr():
        p = ["xor", ["xor", ["var", "x8"], ["var", "x9"]], ["xor", ["var", "x10"], ["var", "x11"]]]
        a = ["and", ["and", ["var", "x12"], ["var", "x13"]], ["and", ["var", "x14"], ["var", "x15"]]]
        return ["xor", p, a]

    expr_ast = {"kind": "expr", "body": ["and", left_expr(), right_expr()]}

    def fn(env):
        lp = (env["x0"] ^ env["x1"] ^ env["x2"] ^ env["x3"]) & (env["x4"] | env["x5"] | env["x6"] | env["x7"])
        rp = (env["x8"] ^ env["x9"] ^ env["x10"] ^ env["x11"]) ^ (env["x12"] & env["x13"] & env["x14"] & env["x15"])
        return int(lp & rp)

    comp = ur_compiler.compile_profile_factored(vs, fn, expr_ast=expr_ast)
    assert comp["decomposed"] is True
    assert comp["profile_rank"] == 1
    assert comp["soundness"] == "cegar-sat"
    # Verify exact match on tricky low/high bit combinations that defeated old strided sampling
    for vec in [
        [0] * 16,
        [1] + [0] * 15,
        [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
        [1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 1],
    ]:
        env = {vs[i]: vec[i] for i in range(16)}
        assert evaluate_circuit(comp["circuit"]["body"], env) == fn(env)


def test_multi_output_shared_encoder_and_lts():
    vs = ["x0", "x1", "x2", "x3", "x4", "x5"]
    fns = {
        "f0": lambda e: ((e["x0"] ^ e["x1"] ^ e["x2"]) & (e["x3"] ^ e["x4"])) ^ e["x5"],
        "f1": lambda e: (e["x0"] ^ e["x1"] ^ e["x2"]) | (e["x3"] & e["x4"] & e["x5"]),
    }
    multi = ur_compiler.compile_multi_profile_factored(vs, fns)
    assert multi["shared_encoder"] is True
    assert multi["profile_rank"] == 1
    for i in range(1 << 6):
        env = {vs[j]: (i >> j) & 1 for j in range(6)}
        for nm, fn in fns.items():
            res = multi["outputs"][nm]
            assert evaluate_circuit(res["circuit"]["body"], env) == fn(env)
            assert ur_compiler.eval_threshold_net(res["threshold_net"], env) == fn(env)

    # LTS with 8 states and 4 actions whose transition depends only on parity(state) and action[0]^action[1]
    states = [f"q{s}" for s in range(8)]
    actions = [f"a{a}" for a in range(4)]
    trans = {}
    for si, s in enumerate(states):
        sp = (si & 1) ^ ((si >> 1) & 1) ^ ((si >> 2) & 1)
        for ai, a in enumerate(actions):
            ap = (ai & 1) ^ ((ai >> 1) & 1)
            ns = states[(sp << 2) | (ap << 1) | (sp ^ ap)]
            ob = sp & ap
            trans[(s, a)] = (ns, ob)
    out = ur_compiler.compile_unified({"kind": "lts", "states": states, "actions": actions, "transitions": trans})
    assert out["validation_errors"] == []
    assert out["shared_encoder"] is True
    assert out["profile_rank"] == 1
    assert ur_compiler.eval_threshold_net(out["compiled_outputs"]["out"]["threshold_net"],
                                         {"s0": 1, "s1": 0, "s2": 0, "a0": 1, "a1": 0}) == 1


# ------------------------------------------------------------ audit regressions (2026-11-17)

def _mod3_counter():
    states, actions = ["S0", "S1", "S2"], ["stay", "inc"]
    t = {("S0", "stay"): ("S0", 1), ("S0", "inc"): ("S1", 0), ("S1", "stay"): ("S1", 0),
         ("S1", "inc"): ("S2", 0), ("S2", "stay"): ("S2", 0), ("S2", "inc"): ("S0", 1)}
    return {"kind": "lts", "states": states, "actions": actions, "transitions": t}


def test_lts_bundle_claims_only_what_the_kernel_rechecks():
    """Audit B5: every link marked kernel-checked must re-verify from the bundle alone,
    and tampering with the extracted step table must be caught."""
    import copy
    from cerp import csir
    out = ur_compiler.compile_unified(_mod3_counter())
    assert out["validation_errors"] == []
    res = csir.recheck(out["csir"])
    assert all(st == "verified" or st.startswith("not kernel-checkable") for _, st in res)
    assert sum(st == "verified" for _, st in res) >= 6       # table≡expr and expr≡net per output
    bad = copy.deepcopy(out["csir"])
    next(n for n in bad["nodes"] if n["id"] == "out_table")["artifact"]["body"]["bits"] ^= 1
    assert any(st == "FAILED" for _, st in csir.recheck(bad))


def test_threshold_net_is_checked_by_the_python_kernel():
    vars8 = [f"x{i}" for i in range(8)]
    res = ur_compiler.compile_profile_factored(vars8, lambda e: sum(e[v] for v in vars8) & 1)
    dnet = ur_compiler.threshold_net_to_dnet(res["threshold_net"])
    assert kernel.check({"relation": "extensional", "vars": vars8, "left": res["expr"], "right": dnet}).ok


def test_lean_certificate_needs_a_specification():
    """Audit B2/B3: without a reference or spec function nothing is certified."""
    vs = ["a", "b", "c"]
    e = {"kind": "expr", "body": ["xor", ["var", "a"], ["var", "b"]]}
    r = ur_compiler._lean_certify_equiv(vs, e, None, verify_net=False)
    assert r["ok"] is False and r["status"] == "no-reference"


def test_cegar_timeout_is_not_a_proof(monkeypatch):
    """Audit B4: a SAT timeout must leave the split labelled sampled, never cegar-sat."""
    from cerp import sat
    vs = [f"x{i}" for i in range(16)]
    body = ["var", "x0"]
    for v in vs[1:]:
        body = ["xor", body, ["var", v]]
    monkeypatch.setattr(sat, "prove_equivalence", lambda claim, time_limit=60.0: ("timeout", None, None))
    comp = ur_compiler.compile_profile_factored(vs, lambda e: sum(e.values()) & 1,
                                                expr_ast={"kind": "expr", "body": body})
    assert comp["soundness"] != "cegar-sat" and comp["soundness"].startswith("sampled")
