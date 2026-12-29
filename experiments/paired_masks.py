"""Re-run the paired benchmark with four contexts and a symmetric pair mask."""
import paired_training as bench
from paired_training import np, sq

WEIGHTS = np.array([[1,0,.4,.6],[0,1,.8,0],[.4,.8,1,0],[.6,0,0,1.]])


def masked(t, folded, weights=WEIGHTS):
    if weights.ndim != 2 or not len(weights) or not np.array_equal(weights,weights.T):
        raise ValueError("expected a nonempty symmetric matrix")
    if not np.isfinite(weights).all() or (weights<0).any():
        raise ValueError("invalid weights")
    n2 = len(t)**2
    k = len(weights)
    if not folded:
        c = np.arange(len(t)) % k
        mask = weights[c[:,None], c]
        target = t @ t.T

        def evaluate(z):
            e = z @ z.T
            e -= target
            scaled = e * mask
            return float(np.vdot(e,scaled))/(4*n2), (scaled @ z)/n2
        return evaluate

    groups = [slice(i,None,k) for i in range(k)]
    flat = lambda a:a.reshape(k,-1)
    fixed = flat(np.stack([t[g].T @ t[g] for g in groups]))
    target = float(np.vdot(fixed,weights @ fixed))

    def evaluate(z):
        s = np.stack([z[g].T @ z[g] for g in groups])
        m = np.stack([t[g].T @ z[g] for g in groups])
        ws = (weights @ flat(s)).reshape(s.shape)
        wm = (weights @ flat(m)).reshape(m.shape)
        grad = np.empty_like(z)
        for i,g in enumerate(groups):
            grad[g] = z[g] @ ws[i] - t[g] @ wm[i]
        loss = (float(np.vdot(s,ws)) + target - 2*float(np.vdot(m,wm)))/(4*n2)
        return loss, grad/n2
    return evaluate


def challenge():
    rng = np.random.default_rng(170)
    max_error = 0.
    for n,k in ((1,1),(2,4),(7,3),(16,4),(17,5)):
        t,z = rng.normal(size=(n,5)),rng.normal(size=(n,3))
        a = rng.random((k,k))
        for w in (np.eye(k), np.zeros((k,k)), np.ones((k,k)), (a+a.T)/2):
            l,g = masked(t,True,w)(z)
            d,h = masked(t,False,w)(z)
            max_error=max(max_error,abs(l-d),float(abs(g-h).max()))
    for w in [np.array([[0.,1.],[0.,1.]]), -np.eye(2),np.array([[np.nan]])]:
        try:
            masked(t,True,w)
        except ValueError:
            continue
        raise AssertionError("invalid weights accepted")

    def oracle(y):
        return sum(WEIGHTS[i%4,j%4]*(sum(y[i]*y[j])-sum(t[i]*t[j]))**2
                   for i in range(n) for j in range(n))/(4*n*n)

    l,g = masked(t,True)(z)
    v = rng.normal(size=z.shape)
    eps = 1e-5
    diff = (oracle(z+eps*v)-oracle(z-eps*v))/(2*eps)
    naive = bench.objective(t,True)(z)[0]
    return dict(max_error=max_error, oracle_error=max(abs(l-oracle(z)),abs(np.vdot(g,v)-diff)),
                mask_error=abs(naive-l), shuffle_loss=abs(masked(t[::-1],True)(z)[0]-l))


if __name__ == '__main__':
    bench.main(masked, challenge, min_gain=None)
