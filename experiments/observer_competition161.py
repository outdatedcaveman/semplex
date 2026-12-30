"""Finite observer test, not a realization of a shtuka. No source code execution."""
import hashlib
import itertools
import json


def spaces():
    for mask in range(1,256,2):
        a=tuple(i for i in range(8) if mask & (1<<i))
        if all(i^j in a for i in a for j in a):
            yield a


def rank(rows):
    pivots=[0]*3
    for i in rows:
        while i:
            j=i.bit_length()-1
            if pivots[j]:
                i ^= pivots[j]
            else:
                pivots[j]=i
                break
    return sum(bool(p) for p in pivots)


def audit(inputs):
    if len(inputs)!=256 or len(set(inputs))!=256 or set(inputs)!=set(itertools.product(spaces(),repeat=2)):
        raise ValueError('domain changed')
    no,yes,wrong,weak=0,0,0,0
    witness=None
    for x,y in inputs:
        truth=set(x).issubset(y)
        yes+=truth
        no+=not truth
        joint=rank(x+y)<=rank(y)
        wrong+=joint!=truth
        if (rank(x)<=rank(y))!=truth:
            weak+=1
            if witness is None:
                witness=(x,y)
        if (1<<rank(x+y))!=len({i^j for i in x for j in y}):
            raise ValueError('image count')
    return dict(truth=yes,false=no,joint_errors=wrong,marginal_errors=weak,first=witness)


def main():
    inputs=list(itertools.product(spaces(), repeat=2))
    results=audit(inputs)
    try:
        audit([inputs[0]]+inputs[:-1])
    except ValueError:
        results['mutant_rejected']=True
    else:
        raise AssertionError('substitution accepted')
    results['pairs']=len(inputs)
    results['domain_sha']=hashlib.sha256(json.dumps(inputs).encode()).hexdigest()
    if results['joint_errors'] or not results['marginal_errors'] or not results['truth'] or not results['false']:
        raise AssertionError('failed registered criteria')
    print(json.dumps(results,indent=2))


if __name__=='__main__':
    main()
