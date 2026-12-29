"""Reproduce Table 1 and distinguish the two possible readings of Figure 4a."""
from collections import Counter
from itertools import product, combinations
from math import log2, comb, isclose
import json


def require(condition):
    if not condition:
        raise ValueError("information audit failed")


def measures(rows):
    n=len(rows[0])
    full=tuple(range(n))

    def entropy(indices):
        c=Counter(tuple(row[j] for j in indices) for row in rows)
        return sum((k/len(rows))*log2(len(rows)/k) for k in c.values())

    h=entropy(full)
    tc=sum(entropy([i]) for i in full)-h
    dtc=h-sum(h-entropy([j for j in full if j!=i]) for i in full)
    co=0
    tse=0
    for k in range(1,n+1):
        for ix in combinations(full,k):
            v=entropy(ix)
            co+=(-1)**(k+1)*v
            tse+=(v+entropy([j for j in full if j not in ix])-h)/(2*comb(n,k))
    return [tc,dtc,co,tc-dtc,tc+dtc,tse]


def audit():
    gates=[[(a,b,a^b) for a,b in product(range(2),repeat=2)],
           [(0,0,0),(1,1,1)],[(a,b,a*b) for a,b in product(range(2),repeat=2)]]
    tab=[measures(x) for x in gates]
    for observed,target in zip(tab,[[1,2,-1,-1,3,1],[2,1,1,1,3,1],
                                    [.811,1,-.189,-.189,1.811,.604]],strict=True):
        require(all(isclose(y,z,abs_tol=.00051) for y,z in zip(observed,target,strict=True)))
    space=list(product(range(2),repeat=7))
    tree=[r for r in space if r[4]==r[0]^r[1] and r[5]==r[2]^r[3] and r[6]==r[4]^r[5]]
    parity=[r for r in space if not sum(r)%2]
    hidden=[r[:4]+r[6:] for r in tree]
    # Forward generation and a separately encoded single gate agree externally.
    direct=[(a,b,c,d,a^b^c^d) for a,b,c,d in product(range(2),repeat=4)]
    require(sorted(hidden)==sorted(direct))
    require([len(tree),len(parity),len(set(tree)&set(parity))]==[16,64,8])
    om=[measures(z)[3] for z in (tree,hidden,parity)]
    require(om==[-1,-3,-5])
    # Changing only the recording scheme, with the same physical circuit.
    readings=[measures([r+(r[-1],)*m for r in tree])[3] for m in range(3)]
    require(readings==[-1,0,1])
    # A reversible relabeling on ALL 128 states, with exactly seven channels.
    # Each target register is toggled by a function of unchanged registers.
    def basis(r):
        a,b,c,d,u,v,w=r
        return a,b,c,d,u^b,v^c^d^a,w^b^c^d
    require(len({basis(x) for x in space})==128)
    require(all(basis(basis(x))==x for x in space))
    relabeled=[basis(x) for x in tree]
    require(all(r[4:]==(r[0],)*3 for r in relabeled))
    fixed_width=[measures(tree)[3],measures(relabeled)[3]]
    require(fixed_width==[-1,2])
    require(measures(space)==measures(list(map(basis,space)))==[0]*6)
    # Same interface on every input. Clamp one intermediate in each circuit.
    # A spare monitor computes a^b in the direct circuit but is unused.
    mismatches=sum((0^c^d)!=(a^b^c^d) for a,b,c,d,_ in direct)
    require(mismatches==8)
    # Even identical passive JOINT records can hide a causal difference.
    # Model one: output copies x. Model two: it copies x's common parent.
    def sample(u,copy_input,clamp=None):
        x=u if clamp is None else clamp
        return x,(x if copy_input else u)
    require(all(sample(u,True)==sample(u,False) for u in (0,1)))
    require(sum(sample(u,True,x)!=sample(u,False,x) for u,x in product(range(2),repeat=2))==2)
    return dict(table1=tab,tree=len(tree),parity=len(parity),omega=om,root_readouts=readings,fixed_width=fixed_width,
                observations_equal=True,clamp_disagreements=mismatches)


if __name__=="__main__":
    print(json.dumps(audit()))
