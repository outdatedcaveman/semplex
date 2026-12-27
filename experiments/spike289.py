"""Spike 289: normalisation vs active duplication (a copier copying a copier) on Synesism F-12 testers.
usage: python spike289.py CHECKS_DIR OUT_JSON   (CHECKS_DIR = synesism hott-ultimate/literature/checks)
"""
import itertools
import json
import sys
import time

CHECKS, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, CHECKS)
sys.setrecursionlimit(100000)
from finite_pool import normal, duplicators, plug  # noqa: E402
from omega_linear_closure import steps, size, beta  # noqa: E402
from two_duplicators import occ, bad_redexes  # noqa: E402

PLAN = {2: 10, 3: 9}
MAX_DUP = 6
CAP, MAXSIZE = 6000, 250
NF_STEPS, NF_SIZE = 300, 400


def lo_step(t):
    """one leftmost-outermost beta step, or None if t is normal"""
    k = t[0]
    if k == 'v':
        return None
    if k == 'l':
        b = lo_step(t[1])
        return None if b is None else ('l', b)
    f, x = t[1], t[2]
    if f[0] == 'l':
        return beta(f[1], x)
    f2 = lo_step(f)
    if f2 is not None:
        return ('a', f2, x)
    x2 = lo_step(x)
    return None if x2 is None else ('a', f, x2)


_nf_cache = {}


def nf_kind(t):
    """'dup' if t's normal form is an abstraction using its variable >= 2 times, 'inert' if it has a
    normal form that is not, 'undecided' if no normal form within the bound"""
    if t in _nf_cache:
        return _nf_cache[t]
    u = t
    res = 'undecided'
    for _ in range(NF_STEPS):
        if size(u) > NF_SIZE:
            break
        v = lo_step(u)
        if v is None:
            res = 'dup' if (u[0] == 'l' and occ(u[1]) >= 2) else 'inert'
            break
        u = v
    _nf_cache[t] = res
    return res


def meetings(t):
    """(active, undecided) flags for redexes (λy.b) N with y used >= 2 times anywhere in t"""
    act = und = False
    stack = [t]
    while stack:
        s = stack.pop()
        k = s[0]
        if k == 'v':
            continue
        if k == 'l':
            stack.append(s[1])
            continue
        f, x = s[1], s[2]
        if f[0] == 'l' and occ(f[1]) >= 2:
            kind = nf_kind(x)
            if kind == 'dup':
                act = True
            elif kind == 'undecided':
                und = True
        stack.append(f)
        stack.append(x)
    return act, und


def explore(t):
    """returns (SN: True/False/None if capped, active, undecided, f12_meeting)"""
    seen, stack, onstack = {t}, [(t, iter(list(steps(t))))], {t}
    a, u = meetings(t)
    h = bad_redexes(t)
    while stack:
        s, it = stack[-1]
        nxt = next(it, None)
        if nxt is None:
            stack.pop(); onstack.discard(s); continue
        if nxt in onstack:
            a2, u2 = meetings(nxt)
            return False, a or a2, u or u2, h or bad_redexes(nxt)
        if nxt in seen:
            continue
        if size(nxt) > MAXSIZE or len(seen) > CAP:
            return None, a, u, h
        seen.add(nxt)
        a2, u2 = meetings(nxt)
        a, u, h = a or a2, u or u2, h or bad_redexes(nxt)
        stack.append((nxt, iter(list(steps(nxt))))); onstack.add(nxt)
    return True, a, u, h


def run():
    pool = duplicators(MAX_DUP)
    res = {"pool_size": len(pool), "plan": PLAN, "by_k": {}}
    tot = {"explorations": 0, "capped": 0, "sn_active": 0, "nonsn_clean": 0, "only_undecided_sn": 0,
           "only_undecided_nonsn": 0, "sn_f12_meeting": 0, "sn": 0, "nonsn": 0}
    ex1, ex2 = [], []
    for k, maxsz in PLAN.items():
        configs = []
        for sz in range(k, maxsz + 1):
            configs += normal(sz, frozenset(), frozenset(range(k)))
        t0 = time.time()
        c = dict.fromkeys(tot, 0)
        for cfg in configs:
            for ds in itertools.product(pool, repeat=k):
                S, act, und, h = explore(plug(cfg, ds))
                c["explorations"] += 1
                if S is None:
                    c["capped"] += 1
                    continue
                if S:
                    c["sn"] += 1
                    if h:
                        c["sn_f12_meeting"] += 1
                    if act:
                        c["sn_active"] += 1
                        if len(ex1) < 20: ex1.append({"config": repr(cfg), "choice": repr(ds)})
                    elif und:
                        c["only_undecided_sn"] += 1
                else:
                    c["nonsn"] += 1
                    if not act and not und:
                        c["nonsn_clean"] += 1
                        if len(ex2) < 20: ex2.append({"config": repr(cfg), "choice": repr(ds)})
                    elif not act and und:
                        c["only_undecided_nonsn"] += 1
        c["seconds"] = round(time.time() - t0)
        res["by_k"][str(k)] = c
        for key in tot:
            tot[key] += c[key]
        print(k, c, flush=True)
        with open(OUT, "w", encoding="utf-8") as f: json.dump(res, f, indent=1)
    capf = tot["capped"] / tot["explorations"]
    v1 = "BROKEN" if tot["sn_active"] >= 1 else ("HELD" if capf <= 0.05 else "NEITHER")
    v2 = "BROKEN" if tot["nonsn_clean"] >= 1 else ("HELD" if capf <= 0.05 else "NEITHER")
    res.update({"totals": tot, "capped_fraction": capf, "examples_sn_active": ex1, "examples_nonsn_clean": ex2,
                "verdicts": {"H289.1": v1, "H289.2": v2}})
    with open(OUT, "w", encoding="utf-8") as f: json.dump(res, f, indent=1)
    print(json.dumps({"totals": tot, "capped_fraction": capf, "verdicts": res["verdicts"]}))


if __name__ == "__main__":
    run()
