"""Post hoc for Spike 379 (not verdicts)."""
import json
from scipy.stats import fisher_exact, mannwhitneyu
R=json.load(open("experiments/results/spike379.json"))["rows"]; ok=[r for r in R if r["acc"]["30"]>=.98]; g=lambda n:[r for r in ok if r["group"]==n]; I,A,P=g("in"),g("out_aperiodic"),g("out_periodic"); e=lambda S:sum(r["exact"] for r in S)
fx=lambda a,b:float(fisher_exact([[e(a),len(a)-e(a)],[e(b),len(b)-e(b)]])[1]); mw=lambda a,b,T:float(mannwhitneyu([r["acc"][T] for r in a],[r["acc"][T] for r in b])[1])
C=[r for r in ok if r["stable"] and r["fidelity"]>=.99]
out=dict(exact_counts=dict(inside=[e(I),len(I)],out_aperiodic=[e(A),len(A)],out_periodic=[e(P),len(P)]),fisher_in_vs_out=fx(I,A+P),fisher_in_vs_out_aperiodic=fx(I,A),min_fit30=dict(inside=min(r["acc"]["30"] for r in I),out_aperiodic=min(r["acc"]["30"] for r in A),out_periodic=min(r["acc"]["30"] for r in P)),
 length_p=dict(in_vs_out_aperiodic={T:mw(I,A,T) for T in ("120","240")},in_vs_out_periodic={T:mw(I,P,T) for T in ("120","240")}),certified={r["idx"]:dict(group=r["group"],exact=r["exact"],acc240=round(r["acc"]["240"],3)) for r in C},blackbox_exact_all=sum(r["blackbox_exact"] for r in R),fidelity_only_certificate=dict(n=len(F:=[r for r in ok if r["fidelity"]>=.99]),exact=e(F)))
open("research/checks/spike379_posthoc.json","w").write(json.dumps(out,indent=1)); print(json.dumps(out,indent=1))
