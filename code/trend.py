import numpy as np
from scipy import stats
import pymannkendall as pmk

def sen(y, alpha=0.05):
    y = np.asarray(y, float); n = len(y)
    i, j = np.triu_indices(n, 1)
    sl = (y[j]-y[i])/(j-i)
    med = np.median(sl)
    # tie-corrected variance for CI (Gilbert 1987)
    _, c = np.unique(y, return_counts=True)
    var = (n*(n-1)*(2*n+5) - np.sum(c*(c-1)*(2*c+5)))/18
    z = stats.norm.ppf(1-alpha/2); C = z*np.sqrt(var)
    N = len(sl); s = np.sort(sl)
    lo = int(np.floor((N-C)/2)); hi = int(np.ceil((N+C)/2))
    return med, s[max(lo,0)], s[min(hi,N-1)]

def intercept(y, b):
    t = np.arange(len(y)); return np.median(np.asarray(y)-b*t)

def tfpw_p(y):
    y = np.asarray(y, float); n = len(y)
    b = sen(y)[0]; t = np.arange(n)
    d = y - b*t
    r1 = np.corrcoef(d[:-1], d[1:])[0,1]
    if abs(r1) < 1e-12: r1 = 0
    yp = (d[1:] - r1*d[:-1]) + b*t[1:]
    return pmk.original_test(yp).p

def lag1(y):
    y = np.asarray(y, float); r = np.corrcoef(y[:-1], y[1:])[0,1]; return r

def all_tests(y):
    y = np.asarray(y, float)
    mk = pmk.original_test(y)
    hr = pmk.hamed_rao_modification_test(y)
    s, lo, hi = sen(y)
    return dict(n=len(y), sen=s, sen_lo=lo, sen_hi=hi, p_mk=mk.p, p_tfpw=tfpw_p(y), p_hr=hr.p, tau=mk.Tau, r1=lag1(y))

def bh(p):
    """Benjamini-Hochberg adjusted p; NaN p-values (test undefined) are left out of the family and returned as NaN."""
    p = np.asarray(p, float); adj = np.full(len(p), np.nan); ok = ~np.isnan(p)
    q = p[ok]; m = len(q); o = np.argsort(q); a = np.empty(m); prev = 1.0
    for rank, idx in zip(range(m, 0, -1), o[::-1]):
        prev = min(prev, q[idx]*m/rank); a[idx] = prev
    adj[ok] = a; return adj

def pettitt(y):
    y = np.asarray(y, float); n = len(y)
    U = np.array([np.sum(np.sign(y[t+1:, None] - y[None, :t+1])) for t in range(n-1)])
    # U_t via direct sum of sign(y_j - y_i), i<=t<j
    K = np.max(np.abs(U)); t = int(np.argmax(np.abs(U)))
    p = min(1.0, 2*np.exp(-6*K**2/(n**3+n**2)))
    return t, p
