"""Transition monoids of small DFAs and the class tests used for transformer length generalisation.

Yang et al. (COLM 2026, arXiv:2608.13433): R-trivial languages  <  regular C-RASP  <  R^omega  <  aperiodic (all strict).
R^omega (their Thm 13) = aperiodic and at most one idempotent in every R-class.  So R-trivial is sufficient for C-RASP
and R^omega is necessary; languages between the two are undecided here (their full procedure is not implemented)."""
from __future__ import annotations


def minimise(D, O, s0):
    """D[x][q] -> state, O[q] -> label.  Returns (D', O', s0') of the reachable minimal Moore machine, states in BFS order."""
    R = [s0]
    for q in R:
        for row in D:
            if row[q] not in R: R.append(row[q])
    c = {q: O[q] for q in R}
    while True:
        sig = {q: (c[q],) + tuple(c[row[q]] for row in D) for q in R}; ids = {}; new = {q: ids.setdefault(sig[q], len(ids)) for q in R}
        if len(ids) == len(set(c.values())): break
        c = new
    c = new; rep = {}
    for q in R: rep.setdefault(c[q], q)
    k = len(rep); return [[c[row[rep[i]]] for i in range(k)] for row in D], [O[rep[i]] for i in range(k)], c[s0]


def monoid(D, cap=20000):
    """Transition monoid as tuples of state maps, acting on the right: (m*a)[q] = a[m[q]]."""
    k = len(D[0]); gens = [tuple(int(v) for v in row) for row in D]; M = [tuple(range(k))]; seen = set(M)
    for m in M:
        for a in gens:
            p = tuple(a[v] for v in m)
            if p not in seen:
                seen.add(p); M.append(p)
                if len(M) > cap: raise ValueError("monoid too large")
    return M, gens


def mul(m, a): return tuple(a[v] for v in m)


def r_classes(M, gens):
    """Strongly connected components of the right Cayley graph."""
    idx = {m: i for i, m in enumerate(M)}; succ = [[idx[mul(m, a)] for a in gens] for m in M]
    def reach(i):
        s = {i}; st = [i]
        while st:
            for j in succ[st.pop()]:
                if j not in s: s.add(j); st.append(j)
        return s
    Rr = [reach(i) for i in range(len(M))]; return [frozenset(j for j in Rr[i] if i in Rr[j]) for i in range(len(M))]


def aper(m):
    seen = {}; p = m; i = 1
    while p not in seen: seen[p] = i; p = mul(p, m); i += 1
    return i - seen[p] == 1


def periodic_witness(D, n=3000):
    """A word (letters) whose state map generates a nontrivial group, found breadth first; proves the language is not aperiodic."""
    gens = [tuple(int(v) for v in row) for row in D]; q = [(tuple(range(len(D[0]))), ())]; seen = {q[0][0]}
    for m, w in q:
        for i, a in enumerate(gens):
            p = mul(m, a)
            if p not in seen:
                if not aper(p): return w + (i,)
                seen.add(p); q.append((p, w + (i,)))
        if len(seen) > n: return None
    return None


def classify(D, O=None, s0=0):
    if O is not None: D, O, s0 = minimise(D, O, s0)
    w = periodic_witness(D)
    if w is not None: return dict(states=len(D[0]), monoid=None, aperiodic=False, r_trivial=False, r_omega=False, verdict="OUT", witness=list(w))
    M, gens = monoid(D); cls = r_classes(M, gens); idem = {i for i, m in enumerate(M) if mul(m, m) == m}
    a = all(aper(m) for m in M); rt = all(len(c) == 1 for c in cls); one = all(len(c & idem) <= 1 for c in set(cls))
    return dict(states=len(D[0]), monoid=len(M), aperiodic=a, r_trivial=rt, r_omega=a and one, verdict="IN" if rt else ("UNDECIDED" if a and one else "OUT"))
