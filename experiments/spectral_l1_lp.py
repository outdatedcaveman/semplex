"""B2-l1: do the known asymptotic constraints force a spectral point's values on GHZ-on-subsets to be l1 (cut-like)?
Variables phi(S), |S|>=2, five parties. Constraints, all necessary for any spectral point:
  phi(V) = 1 (normalisation); phi(S) <= phi(T) for S <= T (GHZ_T restricts to GHZ_S);
  gluing phi(S u T) <= phi(S+q) + phi(T+q) (exact merge at a shared party q);
  Vrana-Christandl for every target S: for all hyperedge weights w >= 0,
     sum_e w_e phi(e) >= phi(S) * min_C sum_e w_e [e crosses C], C a cut splitting S
  <=> (LP duality) exists lambda^S_C >= 0, sum_C lambda^S_C = phi(S), phi(e) >= sum_C lambda^S_C [e crosses C] for all e.
Objective: maximise the pentagon violation on pairs (x's = 1,2,3; y's = a,b): sum_{3 x-pairs + yy} - sum_{6 xy}."""
import itertools
from scipy.optimize import linprog
P = ["a","b","1","2","3"]; V = frozenset(P)
subs = [frozenset(c) for r in range(2,6) for c in itertools.combinations(P,r)]
idx = {S:i for i,S in enumerate(subs)}; nv = len(subs)
cuts = [frozenset(c) for r in range(1,5) for c in itertools.combinations(P,r) if "a" in c]  # each bipartition once
lam = {}
for S in subs:
    for C in cuts:
        if 0 < len(S & C) < len(S): lam[(S,C)] = nv + len(lam)
N = nv + len(lam)
cross = lambda e,C: 1 if 0 < len(e & C) < len(e) else 0
Aub, bub, Aeq, beq = [], [], [], []
def row(): return [0.0]*N
r = row(); r[idx[V]] = 1; Aeq.append(r); beq.append(1)
for S in subs:
    for T in subs:
        if S < T: r = row(); r[idx[S]] = 1; r[idx[T]] = -1; Aub.append(r); bub.append(0)
for S in subs:
    for T in subs:
        for q in P:
            if q in S or q in T: continue
            U = S | T; St, Tt = S | {q}, T | {q}
            if U in idx: r = row(); r[idx[U]] += 1; r[idx[St]] -= 1; r[idx[Tt]] -= 1; Aub.append(r); bub.append(0)
for S in subs:
    keys = [k for k in lam if k[0] == S]
    r = row(); r[idx[S]] = -1
    for k in keys: r[lam[k]] = 1
    Aeq.append(r); beq.append(0)
    for e in subs:
        r = row(); r[idx[e]] = -1
        for (S2,C) in keys: r[lam[(S2,C)]] += cross(e,C)
        Aub.append(r); bub.append(0)

# Upper constraints from asymptotic rank: GHZ_S at exponent R converts to H, so R*phi(S) >= sum_e phi(e).
OMEGA = 2.3714   # known upper bound on the exponent of matrix multiplication (asymptotic rank of the EPR triangle)
for T in [frozenset(t) for t in itertools.combinations(P,3)]:
    a_,b_,c_ = sorted(T)
    r = row(); r[idx[T]] -= OMEGA
    for p,q in [(a_,b_),(a_,c_),(b_,c_)]: r[idx[frozenset((p,q))]] += 1
    Aub.append(r); bub.append(0)

pr = lambda p,q: idx[frozenset((p,q))]
c = row()
for p,q in [("1","2"),("1","3"),("2","3"),("a","b")]: c[pr(p,q)] -= 1
for x in ["1","2","3"]:
    for y in ["a","b"]: c[pr(x,y)] += 1
res = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=[(0,None)]*N, method="highs")
print(res.status, res.message)
print("max pentagon violation =", -res.fun)
phi = {tuple(sorted(S)): round(res.x[idx[S]],4) for S in subs}
for S,v in sorted(phi.items(), key=lambda t:(len(t[0]),t[0])): print(S, v)
