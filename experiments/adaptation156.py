"""Scoped adaptation experiment. Binary features, exact counts, no pretrained weights.

Freeze this design before evaluating. Try each of eight true channels once.
Passive calibration uses all zeros and all ones. Active calibration adds
three rows encoding channel identities. Test every remaining assignment.
Report ambiguity, held-out errors and collateral errors separately. Reject
an adapter as a mechanism if another channel fits calibration equally well.
"""
from itertools import product
import json


def experiment():
    domain=list(product((0,1),repeat=8))
    passive=[domain[0], domain[-1]]
    active=passive+[tuple((j >> i) & 1 for j in range(8)) for i in range(3)]
    # Frozen 2-output linear map. The unknown change is one rank-one update.
    def base(x):
        return sum(x), sum(x[::2])
    def oracle(x,j):
        a,b=base(x)
        return (a+2,b-1) if x[j] else (a,b)
    def updated(x,weight):
        a,b=base(x)
        z=sum(u*v for u,v in zip(x,weight,strict=True))
        return a+2*z,b-z
    masks=list(zip(*[[int(i==j) for j in range(8)] for i in range(8)]))
    def evaluate(rows):
        test=[x for x in domain if x not in rows]
        report=[]
        for j in range(8):
            labels=[oracle(x,j) for x in rows]
            fits=[w for w in masks if [updated(x,w) for x in rows]==labels]
            fitted=fits[0]
            report.append(dict(compatible=len(fits),
                frozen=sum(base(x)!=oracle(x,j) for x in test),
                learned=sum(updated(x,fitted)!=oracle(x,j) for x in test),
                collateral=sum(updated(x,fitted)!=base(x) for x in test if not x[j]),
                supplied=sum(updated(x,masks[j])!=oracle(x,j) for x in test)))
        return {k:sum(r[k] for r in report) for k in report[0]} | dict(cases=8*len(test))
    p,a=evaluate(passive),evaluate(active)
    # Independent rank-one matrix evaluation, including all calibration rows.
    for j in range(8):
        for x in domain:
            actual=tuple(sum((int(k==0 or i%2==0)+delta*int(i==j))*v
                             for i,v in enumerate(x)) for k,delta in enumerate((2,-1)))
            if actual!=oracle(x,j):raise ValueError("matrix discrepancy")
    # Equal passive observations, eight compatible channels. For each missed
    # channel exactly half the domain differs and a quarter suffers side effects.
    if p["compatible"]!=64 or p["learned"]!=7*128 or p["collateral"]!=7*64:
        raise ValueError(p)
    if a["compatible"]!=8 or a["learned"] or a["collateral"] or p["supplied"] or a["supplied"]:
        raise ValueError(a)
    # Matched noisy control. Flip one of the distinguishing responses.
    wrong=0
    for j in range(8):
        for bit in range(3):
            labels=[oracle(x,j) for x in active]
            labels[2+bit]=oracle(active[2+bit],j ^ (1<<bit))
            matches=[w for w in masks if [updated(x,w) for x in active]==labels]
            wrong+=int(len(matches)==1 and matches[0]!=masks[j])
    if wrong!=24:raise ValueError("noise control")
    # Repeat each measurement on three independent calls. This only handles
    # transient corruption. Systematic label errors replicate across calls.
    repaired=0
    for j in range(8):
        for trial in range(9):
            obs=[oracle(x,j) for x in active[2:] for _ in range(3)]
            i=trial//3
            obs[trial]=oracle(active[2+i],j ^ (1<<i))
            candidates=[sum(updated(x,w)!=y for x,y in zip(
                (x for x in active[2:] for _ in range(3)),obs,strict=True)) for w in masks]
            repaired+=int(candidates.count(min(candidates))==1 and candidates.index(min(candidates))==j)
    if repaired!=72:raise ValueError("repeated observations")
    return dict(passive=p,active=a,wrong_after_one_flip=wrong,repaired=repaired)


if __name__=="__main__":
    print(json.dumps(experiment(),sort_keys=True))
