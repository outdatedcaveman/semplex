"""Compare a shared assignment with local refits on a triangle of observations."""
from itertools import combinations, product
import json


def audit(observations):
    if len(observations)!=8 or set(observations)!=set(product((0,1),repeat=3)):
        raise ValueError('wrong observation domain')
    rows=[]
    for y in observations:
        feasible=[]
        for i,j in ((0,1),(1,2),(2,0)):
            b=y[len(feasible)]
            feasible.append({x for x in product((0,1),repeat=3) if x[i]^x[j]==b})
        shared=set.intersection(*feasible)
        paired=all(a & b for a,b in combinations(feasible,2))
        predicted=(sum(y)%2==0)
        if not paired or predicted!=bool(shared) or len(shared) not in (0,2):
            raise AssertionError(y)
        rows.append(dict(labels=y,pairwise=paired,common=len(shared),even=predicted))
    return rows


def main():
    domain=list(product(range(2),repeat=3))
    rows=audit(domain)
    try:
        audit(domain[:-1]+domain[:1])
    except ValueError:
        pass
    else:
        raise AssertionError('duplicate accepted')
    bad=sum(r['pairwise'] and not r['common'] for r in rows)
    if bad!=4:
        raise AssertionError('missing control')
    print(json.dumps(dict(rows=rows,local_false_positives=bad,mutant_rejected=True),indent=2))


if __name__=='__main__':
    main()
