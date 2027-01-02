"""Which of the 16 automata of Spikes 180-216 can a transformer length-generalise on?  (criterion: cerp/monoid.py)"""
import json, pathlib
from experiments import spike109 as S109, spike87 as S87
from cerp.monoid import classify
R=pathlib.Path("experiments/results"); out=[]
for A in json.load(open(S87.PRED))["automata"]:
    D,O=S109.automaton(A); r=dict(id=A["id"],**classify([list(map(int,x)) for x in D],[int(v) for v in O],int(A["s0"])))
    for s in ("spike186","spike216"):
        f=R/f"{s}_raw"/f"{A['id']}.json"
        if f.exists(): d=json.loads(f.read_text()); r[s]=dict(fit=round(d["fit"],3),exact=d.get("R_exact"))
    out.append(r); print(r)
json.dump(out,open("research/checks/f1_class_audit.json","w"),indent=1)
