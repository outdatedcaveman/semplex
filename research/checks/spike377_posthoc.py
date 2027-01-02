"""Post hoc for Spike 377 (not verdicts): beta from the normalised margin; how demanding H377.4 was; reachable ceiling for H377.1."""
import json, numpy as np
from experiments import msmc as S, spike377 as X
TK=X.tasks(); z=np.load(X.RAW/"nets.npz"); W=S.counts(z["ix"],z["fit"],20,slice(None),64); bits=((np.arange(64)[:,None]>>np.arange(6))&1).astype(bool); D={}; c=np.zeros((90,64))
for q in range(4): D.update({int(k):v for k,v in json.loads((X.RAW/f"pn_{q}.json").read_text()).items()})
for r in (0,1):
    for q in range(4): s=np.load(X.RAW/f"smc_{r}_{q}.npz"); c[s["ts"]]+=s["cnt"]
pn=np.array([[D[g] for g in r] for r in S.comps(6,[t[:2] for t in TK])]); th=np.array([[(t[2]>>x)&1 for x in range(64) if not (t[1]>>x)&1] for t in TK],bool); acc=np.stack([(bits==h).mean(1) for h in th]); out={}
P={"law":np.exp(S.lsm(-3.2557*pn)),"prior":c/c.sum(1,keepdims=True)}; N=W.sum(1); ana=(W*acc).sum(1)/N; mu=z["mu"].reshape(90,20); ft=z["fit"].reshape(90,20); rng=np.random.default_rng(0)
for i,d in enumerate((2,5,8)):
    s=np.arange(30*i,30*i+30); m=float(np.median(mu[s][ft[s]])); pair=[]
    for t in s:
        w=W[t]; n=w.sum(); A=(bits[:,None]==bits[None]).mean(2); pair.append((w@A@w-n)/(n*(n-1)))
    B=[S.beta_fit(W[j],-pn[j])[0] for j in (s[rng.integers(0,30,30)] for _ in range(300))]; b=S.beta_fit(W[s],-pn[s])[0]
    o=dict(norm_margin=m,beta_refit=b,beta_ci=np.percentile(B,[2.5,97.5]).tolist(),beta_from_norm_margin=float(np.exp(3.1956)*m**.6487),pairwise_seed_agreement=float(np.average(pair,weights=N[s])),acc_nets=float(np.average(ana[s],weights=N[s])),ll_refit=float((W[s]*S.lsm(-b*pn[s])).sum()/N[s].sum()))
    for k,p in P.items(): a=(p[s]*acc[s]).sum(1); o[k]=dict(acc=float(np.average(a,weights=N[s])),per_task_corr=float(np.corrcoef(a,ana[s])[0,1]),per_task_mae=float(np.abs(a-ana[s]).mean()))
    G=.5*S.smooth(c[s])+.5*S.lsm(-3.2557*pn[s]); o["ll_equal_mixture"]=float((W[s]*S.lsm(G)).sum()/N[s].sum()); out[d]=o
q=np.load(S.RES/"spike374_raw/nets.npz"); m=float(np.median(q["mu"][q["fit"]])); out["spike374_clean_n6"]=dict(norm_margin=m,beta_from_norm_margin=float(np.exp(3.1956)*m**.6487),beta_measured=json.load(open(S.RES/"spike374.json"))["beta_measured"])
open("research/checks/spike377_posthoc.json","w").write(json.dumps(out,indent=1)); print(json.dumps(out,indent=1))
