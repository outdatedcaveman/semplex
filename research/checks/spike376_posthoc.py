"""Post hoc for Spike 376 (not verdicts): which measured state variable does beta follow across all 28 cells?"""
import json, numpy as np
from scipy.stats import spearmanr
X=json.load(open("experiments/results/spike376.json"))["cells"]; drop={k for k in X if k.startswith("matched_8_")}  # identical to fixed_8
X={k:x for k,x in X.items() if k not in drop}; b=np.array([x["beta"] for x in X.values()]); arm=np.array([x["arm"] for x in X.values()]); out={}
V={"log raw margin":np.log([x["m_mean"] for x in X.values()]),"log normalised margin":np.log([x["m_norm"] for x in X.values()]),"log width":np.log([x["w"] for x in X.values()]),"log step":np.log([x["t"] for x in X.values()]),"log seen loss":np.log([x["loss"] for x in X.values()])}
def loo(Z):
    A=np.c_[np.ones(len(b)),Z]; e=np.zeros(len(b))
    for g in ("fixed","matched","gd","adam"):
        k=arm!=g; e[~k]=A[~k]@np.linalg.lstsq(A[k],np.log(b[k]),rcond=None)[0]-np.log(b[~k])
    return float(np.abs(e).mean())
for k,v in V.items():
    A=np.c_[np.ones(len(b)),v]; c=np.linalg.lstsq(A,np.log(b),rcond=None)[0]; out[k]=dict(spearman=float(spearmanr(v,b)[0]),power=float(c[1]),leave_arm_out_mean_abs_log_error=loo(v[:,None]))
out["constant"]=dict(leave_arm_out_mean_abs_log_error=loo(np.zeros((len(b),0))))
out["normalised margin + width"]=dict(leave_arm_out_mean_abs_log_error=loo(np.c_[V["log normalised margin"],V["log width"]]))
o375=json.load(open("experiments/results/spike375.json"))["w"]; c=np.linalg.lstsq(np.c_[np.ones(len(b)),V["log normalised margin"]],np.log(b),rcond=None)[0]
out["spike375_check"]={w:dict(beta=x["beta_measured"],from_normalised_margin=float(np.exp(c[0]+c[1]*np.log(x["median_margin"])))) for w,x in o375.items()}
open("research/checks/spike376_posthoc.json","w").write(json.dumps(out,indent=1)); print(json.dumps(out,indent=1))
