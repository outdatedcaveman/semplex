"""Is P0NonCut's K2,3 routing rate a point of the asymptotic spectrum of tensors?
Necessary condition (Vrana-Christandl, CMP 352 (2017)): a product H of GHZ_n states on hyperedges
converts asymptotically to GHZ on all parties at rate mincut(H). A spectral point with value
n^phi(S) on GHZ_n shared by S must then satisfy  sum_{e in H} phi(e) >= mincut(H) * phi(V)."""
import itertools, networkx as nx
A, B = ["a","b"], ["1","2","3"]; V = A + B
G = nx.complete_bipartite_graph(A, B)
def phi(S):                       # cheapest Steiner tree in K2,3 (brute force, as in P0NonCut)
    S = set(S)
    if len(S) <= 1: return 0
    best = 99
    for k in range(len(V)+1):
        for extra in itertools.combinations([v for v in V if v not in S], k):
            T = S | set(extra)
            if nx.is_connected(G.subgraph(T)): best = min(best, len(T)-1)
    return best
def mincut(H):                    # hypergraph min cut over nontrivial vertex bipartitions
    best = 99
    for r in range(1, len(V)):
        for side in itertools.combinations(V, r):
            s = set(side); best = min(best, sum(1 for e in H if 0 < len(s & set(e)) < len(e)))
    return best
assert phi(("a","b")) == 2 and phi(("1","2")) == 2 and phi(("a","1")) == 1 and phi(V) == 4
tests = {"K2,3 graph tensor": [(x,y) for x in A for y in B],
         "K5 graph tensor": list(itertools.combinations(V, 2)),
         "pentagon pairs": [("1","2"),("1","3"),("2","3"),("a","b")]}
for name, H in tests.items():
    lhs, rhs = sum(phi(e) for e in H), mincut(H) * phi(V)
    print(f"{name:20s} sum phi = {lhs:2d}   mincut*phi(V) = {rhs:2d}   {'OK' if lhs >= rhs else 'VIOLATED'}")
# known spectral points pass: flattening across cut C, quantum-type star with weights theta
C = {"a","1"}; flat = lambda S: 1 if 0 < len(set(S) & C) < len(S) else 0
for name, H in tests.items():
    assert sum(flat(e) for e in H) >= mincut(H) * flat(V)
print("flattening passes all three (sanity)")
