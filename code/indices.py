import os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV = os.path.join(HERE, '..', 'data', 'chirps_hamadan_amsterdam_1981_2025_final.csv')

def load(path=DEFAULT_CSV):
    d = pd.read_csv(path, parse_dates=['Date']).set_index('Date')
    return d.rename(columns={'Hamedan_mm':'Hamedan','Amsterdam_mm':'Amsterdam'})

def max_run(mask):
    best = cur = 0
    for v in mask:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best

def p95_thresholds(x, base=('1981','2010'), q=(95,99)):
    b = x.loc[base[0]:base[1]]
    w = b[b >= 1].dropna()
    return {k: np.percentile(w, k) for k in q}   # numpy default linear interpolation

def annual_indices(x, group, thr):
    rows = {}
    for g, s in x.groupby(group):
        s = s.dropna() if False else s
        v = s.values
        wet = v >= 1
        valid = ~np.isnan(v)
        r = {}
        r['PRCPTOT'] = np.nansum(v[wet & valid])            # sum of wet days (>=1 mm)
        r['PRCP_ALL'] = np.nansum(v)
        r['RR1'] = int(np.sum(wet & valid))
        for t in (10, 20, 25, 50):
            r[f'R{t}'] = int(np.sum((v >= t) & valid))
        r['CDD'] = max_run((v < 1) & valid)
        r['CWD'] = max_run(wet & valid)
        r['Rx1day'] = np.nanmax(v)
        r['Rx5day'] = pd.Series(v).rolling(5, min_periods=5).sum().max()
        r['SDII'] = r['PRCPTOT'] / r['RR1'] if r['RR1'] else np.nan
        r['R95p'] = np.nansum(v[v > thr[95]])
        r['R99p'] = np.nansum(v[v > thr[99]])
        rows[g] = r
    return pd.DataFrame(rows).T
