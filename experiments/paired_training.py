"""Reproduce with python experiments/paired_training.py. Writes JSON to stdout."""
import os
for env in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[env] = "1"
import json
import time
import hashlib
import numpy as np


def sq(x):
    return float(np.vdot(x, x))


def objective(t, folded):
    n2 = len(t)**2
    if folded:
        target = sq(t.T @ t)

        def evaluate(z):
            s, mixed = z.T @ z, t.T @ z
            return (sq(s) + target - 2*sq(mixed))/(4*n2), (z @ s - t @ mixed)/n2
    else:
        gram = t @ t.T

        def evaluate(z):
            e = z @ z.T
            e -= gram
            return sq(e)/(4*n2), (e @ z)/n2
    return evaluate


def train(x, t, start, folded, steps, make):
    now = time.perf_counter()
    w, v = [a.copy() for a in start]
    evaluate = make(t, folded)
    losses = []
    for _ in range(steps):
        h = np.tanh(x @ w)
        loss, delta = evaluate(h @ v)
        losses.append(loss)
        w -= 0.65*(x.T @ ((delta @ v.T)*(1-h*h)))
        v -= 0.65*(h.T @ delta)
    return (w, v), np.array(losses), time.perf_counter()-now


def predict(model, x, t, test):
    w, v = model
    centers = (t.T @ (np.tanh(x @ w) @ v))/t.sum(0)[:, None]
    z = np.tanh(test @ w) @ v
    return ((z[:, None, :] - centers)**2).sum(2).argmin(1)


def challenge():
    rng = np.random.default_rng(159)
    largest = 0.
    for n, d, k in [(1,3,1), (2,3,6), (7,2,4), (10,4,4)]:
        t = rng.normal(size=(n,k))
        for z in [rng.normal(size=(n,d)), np.zeros((n,d)), np.ones((n,d))]:
            a, b = (objective(t, f)(z) for f in [True, False])
            largest = max(largest, abs(a[0]-b[0]), float(abs(a[1]-b[1]).max()))
    z, t = np.eye(3)[:, :2], np.eye(3)[:, :2]
    shuffled = t[::-1]
    assert np.array_equal(shuffled.T @ shuffled, t.T @ t)
    wrong = objective(shuffled, True)(z)[0]
    mask_error = abs(wrong - sq((z @ z.T - shuffled @ shuffled.T)*(1-np.eye(3)))/36)
    z, t = rng.normal(size=(5,3)), rng.normal(size=(5,2))

    def scalar(y):
        return sum((sum(i*j for i,j in zip(y[u],y[v])) -
                    sum(i*j for i,j in zip(t[u],t[v])))**2
                   for u in range(5) for v in range(5))/100

    loss, grad = objective(t, True)(z)
    diff = abs(loss-scalar(z))
    for i in np.ndindex(z.shape):
        e = np.zeros_like(z)
        e[i] = 1e-5
        diff = max(diff, abs((scalar(z+e)-scalar(z-e))/2e-5-grad[i]))
    return dict(max_error=largest, mask_error=mask_error, shuffle_loss=wrong, oracle_error=diff)


def main(make=objective, audit=challenge, min_gain=.02):
    import sklearn
    from sklearn.datasets import load_digits
    from sklearn.model_selection import train_test_split
    from threadpoolctl import threadpool_info
    check = audit()
    x, y = load_digits(return_X_y=True)
    ids, held = train_test_split(np.arange(len(y)), train_size=1200, stratify=y, random_state=159)
    mean = x[ids].mean(0)
    x, test = (x[ids]-mean)/16, (x[held]-mean)/16
    t = np.eye(10)[y[ids]]
    rows = []
    for j, seed in enumerate([11,23,37]):
        rng = np.random.default_rng(seed)
        initial = rng.normal(size=(64,32))/8, rng.normal(size=(32,10))/10
        order = [bool(j % 2), not bool(j % 2)]
        for f in order:
            train(x,t,initial,f,2,make)
        results = {f:train(x,t,initial,f,60,make) for f in order}
        a, b = results[False], results[True]
        base, dense, fast = (predict(m,x,t,test) for m in (initial,a[0],b[0]))
        rows.append(dict(seed=seed, folded_first=order[0], dense_s=a[2], folded_s=b[2],
            speedup=a[2]/b[2], initial_loss=a[1][0], last_loss=b[1][-1],
            loss_error=float(abs(a[1]-b[1]).max()),
            weight_error=max(float(abs(u-v).max()) for u,v in zip(a[0],b[0])),
            disagreements=int((dense!=fast).sum()), correct=int((fast==y[held]).sum()),
            initial_correct=int((base==y[held]).sum())))
    check.update(max_drift=max(row['weight_error'] for row in rows),
        max_loss_error=max(row['loss_error'] for row in rows),
        mismatches=sum(row['disagreements'] for row in rows),
        median_speedup=float(np.median([row['speedup'] for row in rows])),
        gain=sum(r['correct']-r['initial_correct'] for r in rows)/(3*len(held)))
    pools = [[p['internal_api'], p['num_threads']] for p in threadpool_info()]
    print(json.dumps(dict(check=check,runs=rows, test=len(held), train=len(ids),
        split_sha=hashlib.sha256(held.astype('<i8').tobytes()).hexdigest(),
        numpy=np.__version__, sklearn=sklearn.__version__, threads=pools),indent=2,allow_nan=False))
    if not (pools and all(n==1 for _,n in pools) and check['median_speedup']>2 and
            (min_gain is None or check['gain']>min_gain) and check['mismatches']==0 and check['max_drift']<1e-8
            and check['max_loss_error']<1e-8 and check['max_error']<1e-10 and
            check['oracle_error']<1e-8 and min(check['mask_error'],check['shuffle_loss'])>0):
        raise SystemExit("Predeclared criterion failed")


if __name__ == "__main__":
    main()
