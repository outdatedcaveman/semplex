"""Post hoc for Spike 375 (not verdicts): per-replicate implied beta, and paired bootstrap of the drift with width."""
import json, numpy as np
from experiments import msmc as S, spike375 as X
PN=S.pn4(); pn=np.array([PN[g] for g in S.comps(4,X.tasks())]); fit=lambda W,p:S.beta_fit(W,-p)[0]; D={}; out={}
for w in X.WID:
    z,_=X.usable(w); c=np.zeros((2,3,200,16))
    for q in range(4): s=np.load(X.RAW/f"smc_{w}_{q}.npz"); c[:,:,s["ts"]]=s["cnt"]
    p=c/c.sum(3,keepdims=True); W=np.array([np.bincount(a[f],minlength=16) for a,f in zip(z["ix"].reshape(-1,40)[:,20:],z["fit"].reshape(-1,40)[:,20:])],float); D[w]=(p,W)
    bm=fit(W,pn); fz=S.lsm(-3.2557*pn); L=S.smooth(p.mean(0))[2]; d=((W*(L-fz)).sum(1),W.sum(1))
    r=np.random.default_rng(1); B=[d[0][i].sum()/d[1][i].sum() for i in (r.integers(0,200,200) for _ in range(1000))]
    out[w]=dict(replicate_ratios=[fit(p[j,2],pn)/bm for j in (0,1)],replicate_tv_by_level=[float(.5*np.abs(p[0,l]-p[1,l]).sum(1).mean()) for l in range(3)],margin_minus_path_norm=float(d[0].sum()/d[1].sum()),ci=np.percentile(B,[2.5,97.5]).tolist())
def rat(w,i): p,W=D[w]; return fit(p.mean(0)[2][i],pn[i])/fit(W[i],pn[i])
r=np.random.default_rng(0); I=[r.integers(0,200,200) for _ in range(400)]
out["ratio_drift_32_minus_4"]=dict(value=rat(32,np.arange(200))-rat(4,np.arange(200)),ci=np.percentile([rat(32,i)-rat(4,i) for i in I],[2.5,97.5]).tolist())
fb=[fit(D[32][1][i],pn[i])-fit(D[4][1][i],pn[i]) for i in I]
out["measured_beta_32_minus_4"]=dict(value=fit(D[32][1],pn)-fit(D[4][1],pn),ci=np.percentile(fb,[2.5,97.5]).tolist())
open("research/checks/spike375_posthoc.json","w").write(json.dumps(out,indent=1)); print(json.dumps(out,indent=1))
