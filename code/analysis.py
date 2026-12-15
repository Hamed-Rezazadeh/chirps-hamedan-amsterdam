"""Revised analysis for the Hamedan–Amsterdam CHIRPS v3 manuscript.
Run:  python code/analysis.py   (see README.md and requirements.txt)
"""
import sys, os, warnings
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from indices import load, p95_thresholds, annual_indices, max_run
from trend import all_tests, sen, bh, pettitt, lag1
import pymannkendall as pmk
warnings.filterwarnings('ignore')

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', os.path.join(HERE, '..', 'results')); os.makedirs(OUT, exist_ok=True)
CSV = os.environ.get('CSV', os.path.join(HERE, '..', 'data', 'chirps_hamadan_amsterdam_1981_2025_final.csv'))
d = load(CSV); CITIES = ['Hamedan', 'Amsterdam']
FAMILY = ['PRCP_ALL', 'RR1', 'R10', 'R20', 'CDD', 'CWD', 'Rx1day', 'Rx5day', 'SDII', 'R95p']   # 10 testable indices
DESCR_ONLY = ['R25', 'R50', 'R99p']
NAME = {'PRCP_ALL': 'Ptot (all days)', 'PRCPTOT': 'PRCPTOT (wet days >=1 mm)'}
thr = {c: p95_thresholds(d[c]) for c in CITIES}

def idx_cal(c):
    x = d[c]; return annual_indices(x, x.index.year, thr[c])
def idx_wy(c):
    x = d[c]; wy = x.index.year + (x.index.month >= 10)
    a = annual_indices(x, wy, thr[c]); return a.loc[1982:2025]          # WY1981 / WY2026 incomplete

def run_tests(series_by_city, keys, label, years_slice=None):
    rows = []
    for c in CITIES:
        df = series_by_city[c]
        if years_slice: df = df.loc[years_slice[0]:years_slice[1]]
        for k in keys:
            y = df[k].values.astype(float)
            t = all_tests(y); mean = y.mean()
            r = dict(setting=label, city=c, index=k, n=len(y), mean=mean, sd=y.std(ddof=1), zero_years=int((y == 0).sum()),
                     sen_per_decade=t['sen']*10, ci_lo=t['sen_lo']*10, ci_hi=t['sen_hi']*10,
                     pct_per_decade=(t['sen']*10/mean*100) if mean else np.nan, r1=t['r1'],
                     p_mk=t['p_mk'], p_tfpw=t['p_tfpw'], p_hr=t['p_hr'])
            z_mk = pmk.original_test(y).z; z_hr = pmk.hamed_rao_modification_test(y).z
            r['hr_var_ratio'] = (z_mk/z_hr)**2 if z_hr else np.nan
            rows.append(r)
    R = pd.DataFrame(rows)
    for m in ['p_mk', 'p_tfpw', 'p_hr']:                                  # BH over all 2 cities x indices, per method
        R['bh_'+m[2:]] = bh(R[m].values)
    # supplementary: Hamed-Rao applied only when it inflates variance (var ratio >= 1); otherwise original MK p
    R['p_hr_capped'] = np.where(R['hr_var_ratio'] >= 1, R['p_hr'], R['p_mk']); R['bh_hr_capped'] = bh(R['p_hr_capped'].values)
    R['all_methods_raw_sig'] = (R[['p_mk', 'p_tfpw', 'p_hr']] < 0.05).all(axis=1)
    R['any_method_raw_sig'] = (R[['p_mk', 'p_tfpw', 'p_hr']] < 0.05).any(axis=1)
    R['robust'] = (R[['bh_mk', 'bh_tfpw', 'bh_hr']] < 0.05).all(axis=1)
    return R

cal = {c: idx_cal(c) for c in CITIES}; wy = {c: idx_wy(c) for c in CITIES}

# ---- 1. descriptive statistics (calendar year) incl. PRCPTOT definition check and descriptive-only indices
desc = []
for c in CITIES:
    for k in FAMILY + ['PRCPTOT'] + DESCR_ONLY:
        y = cal[c][k].values.astype(float)
        desc.append(dict(city=c, index=k, mean=y.mean(), sd=y.std(ddof=1), cv_pct=y.std(ddof=1)/y.mean()*100,
                         median=np.median(y), min=y.min(), max=y.max(), zero_years=int((y == 0).sum()), n=len(y)))
desc = pd.DataFrame(desc); desc.to_csv(f'{OUT}/T1_descriptive_calendar_year.csv', index=False)

# ---- 2. trend tests: calendar year, water year, 1981-2020 sensitivity
T_cal = run_tests(cal, FAMILY, 'calendar_1981_2025')
T_wy = run_tests(wy, FAMILY, 'water_year_1982_2025')
T_s20 = run_tests(cal, FAMILY, 'calendar_1981_2020', (1981, 2020))
T_all = pd.concat([T_cal, T_wy, T_s20]); T_all.to_csv(f'{OUT}/T2_trend_tests_all_settings.csv', index=False)

# ---- 3. seasonal totals (Dec assigned to following winter), 1982-2025 for DJF
seas_series = {}
for c in CITIES:
    x = d[c]; m = x.index.month
    s = pd.Series(np.select([np.isin(m, [12, 1, 2]), np.isin(m, [3, 4, 5]), np.isin(m, [6, 7, 8])], ['DJF', 'MAM', 'JJA'], 'SON'), index=x.index)
    yr = x.index.year + (m == 12)
    tab = x.groupby([yr, s]).sum().unstack()
    tab = tab.loc[1982:2025]; seas_series[c] = tab
T_seas = run_tests(seas_series, ['DJF', 'MAM', 'JJA', 'SON'], 'seasonal_totals_1982_2025')
T_seas.to_csv(f'{OUT}/T3_seasonal_trends.csv', index=False)

# ---- 4. monthly climatology and seasonality
mon = {c: d[c].groupby([d.index.year, d.index.month]).sum().groupby(level=1).mean() for c in CITIES}
pd.DataFrame(mon).to_csv(f'{OUT}/T4_monthly_climatology.csv')

# ---- 5. change-point (Pettitt) and endpoint sensitivity for Ptot
cp = []
for c in CITIES:
    y = cal[c]['PRCP_ALL']; t, p = pettitt(y.values)
    cp.append(dict(city=c, change_year=int(y.index[t]+1), pettitt_p=p))
pd.DataFrame(cp).to_csv(f'{OUT}/T5_pettitt_Ptot.csv', index=False)

# ---- 6. power: smallest linear trend (% of mean per decade) detectable at 80% power (MK, alpha 0.05), AR(1) noise
def mk_p_vec(Y):
    n = Y.shape[1]; i, j = np.triu_indices(n, 1)
    S = np.sign(Y[:, j]-Y[:, i]).sum(axis=1); var = n*(n-1)*(2*n+5)/18
    z = np.where(S > 0, (S-1)/np.sqrt(var), np.where(S < 0, (S+1)/np.sqrt(var), 0))
    from scipy.stats import norm; return 2*(1-norm.cdf(np.abs(z)))
def mdt(y, nsim=3000, seed=1):
    rng = np.random.default_rng(seed); n = len(y); mu, sd = y.mean(), y.std(ddof=1); r = max(lag1(y), 0)
    t = np.arange(n)
    for pct in np.arange(1, 60.5, 0.5):                                    # % of mean per decade
        b = mu*pct/100/10
        e = np.zeros((nsim, n)); e[:, 0] = rng.normal(0, sd, nsim)
        for k in range(1, n): e[:, k] = r*e[:, k-1] + rng.normal(0, sd*np.sqrt(1-r**2), nsim)
        if (mk_p_vec(e + b*t) < 0.05).mean() >= 0.8: return pct
    return np.nan
pw = [dict(city=c, index=k, min_detectable_pct_per_decade=mdt(cal[c][k].values.astype(float))) for c in CITIES for k in ['PRCP_ALL', 'RR1', 'Rx1day', 'CDD']]
pd.DataFrame(pw).to_csv(f'{OUT}/T6_power.csv', index=False)

# ---- 7. daily-structure diagnostics and wet-day-threshold sensitivity
diag, thrs = [], []
for c in CITIES:
    x = d[c].dropna()
    diag.append(dict(city=c, pct_days_gt_0_01mm=(x > 0.01).mean()*100, pct_days_ge_0_1mm=(x >= 0.1).mean()*100, pct_days_ge_1mm=(x >= 1).mean()*100,
                     pct_total_from_days_lt_1mm=x[x < 1].sum()/x.sum()*100, max_daily=x.max()))
    for th in [0.1, 1, 2, 5]:
        xx = d[c]; g = xx.index.year
        rr = xx.groupby(g).apply(lambda s: int((s >= th).sum()))
        cdd = xx.groupby(g).apply(lambda s: max_run((s < th).values & ~np.isnan(s.values)))
        cwd = xx.groupby(g).apply(lambda s: max_run((s >= th).values & ~np.isnan(s.values)))
        for nm, s in [('RR', rr), ('CDD', cdd), ('CWD', cwd)]:
            t = all_tests(s.values.astype(float))
            thrs.append(dict(city=c, threshold_mm=th, index=nm, mean=s.mean(), sen_per_decade=t['sen']*10, p_mk=t['p_mk'], p_hr=t['p_hr']))
pd.DataFrame(diag).to_csv(f'{OUT}/T7_daily_structure_diagnostics.csv', index=False)
pd.DataFrame(thrs).to_csv(f'{OUT}/T8_wetday_threshold_sensitivity.csv', index=False)

# ---- Figures
plt.rcParams.update({'font.size': 9})
# Fig A: forest plot of % change per decade (CI), calendar year vs water year
fig, axes = plt.subplots(1, 2, figsize=(11, 5), sharey=True)
for ax, c in zip(axes, CITIES):
    for off, (T, col, lab) in zip([-0.15, 0.15], [(T_cal, 'tab:blue', 'Calendar year 1981–2025'), (T_wy, 'tab:orange', 'Water year 1982–2025')]):
        s = T[T.city == c].set_index('index').loc[FAMILY]
        yy = np.arange(len(FAMILY)) + off
        mean = s['mean']
        ax.errorbar(s.pct_per_decade, yy, xerr=[(s.pct_per_decade-s.ci_lo/mean*100*1).abs()*0+ (s.pct_per_decade - s.ci_lo*100/mean), (s.ci_hi*100/mean - s.pct_per_decade)], fmt='o', color=col, label=lab, ms=4, capsize=2)
    ax.axvline(0, color='k', lw=0.8); ax.set_title(c); ax.set_xlabel('Sen’s slope (% of mean per decade, 95% CI)')
    ax.set_yticks(range(len(FAMILY))); ax.set_yticklabels([NAME.get(k, k) for k in FAMILY]); ax.grid(alpha=.3)
axes[0].invert_yaxis(); h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc='lower center', ncol=2, fontsize=8, frameon=False); fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(f'{OUT}/Fig_forest_trends.png', dpi=300); plt.close(fig)
# Fig B: monthly climatology
fig, axes = plt.subplots(1, 2, figsize=(10, 3.5), sharey=False)
for ax, c in zip(axes, CITIES):
    ax.bar(range(1, 13), mon[c].values, color='tab:blue'); ax.set_title(c); ax.set_xlabel('Month'); ax.set_ylabel('Mean monthly precipitation (mm)'); ax.set_xticks(range(1, 13))
fig.tight_layout(); fig.savefig(f'{OUT}/Fig_monthly_climatology.png', dpi=300); plt.close(fig)
# Fig C: key annual series (calendar year) with Sen line
keys = ['PRCP_ALL', 'RR1', 'Rx1day', 'CDD']; ylab = {'PRCP_ALL': 'Ptot (mm)', 'RR1': 'Wet days (d)', 'Rx1day': 'Rx1day (mm)', 'CDD': 'CDD (d)'}
fig, axes = plt.subplots(4, 2, figsize=(10, 10), sharex=True)
for j, c in enumerate(CITIES):
    for i, k in enumerate(keys):
        ax = axes[i, j]; y = cal[c][k]; ax.plot(y.index, y.values, '-o', ms=3, lw=1, alpha=.8)
        b, lo, hi = sen(y.values); t = np.arange(len(y)); ic = np.median(y.values - b*t)
        ax.plot(y.index, ic+b*t, 'r--'); r = T_cal[(T_cal.city == c) & (T_cal['index'] == k)].iloc[0]
        ax.text(.02, .92, f"Sen {r.sen_per_decade:+.2f}/dec [{r.ci_lo:.2f}, {r.ci_hi:.2f}]; MK p={r.p_mk:.2f}", transform=ax.transAxes, va='top', fontsize=8)
        ax.set_ylabel(ylab[k]); ax.grid(alpha=.3)
        if i == 0: ax.set_title(c)
fig.tight_layout(); fig.savefig(f'{OUT}/Fig_annual_series.png', dpi=300); plt.close(fig)

# ---- console summary
pd.set_option('display.width', 220); pd.set_option('display.max_columns', 30)
for nm, T in [('CALENDAR', T_cal), ('WATER YEAR', T_wy), ('1981-2020', T_s20), ('SEASONAL', T_seas)]:
    print('\n==', nm); print(T[['city', 'index', 'n', 'mean', 'sen_per_decade', 'ci_lo', 'ci_hi', 'pct_per_decade', 'p_mk', 'p_tfpw', 'p_hr', 'bh_mk', 'bh_tfpw', 'bh_hr', 'hr_var_ratio']].round(3).to_string(index=False))
print('\nPettitt\n', pd.DataFrame(cp)); print('\nPower\n', pd.DataFrame(pw)); print('\nDiag\n', pd.DataFrame(diag).round(2))
print('\nThreshold sens\n', pd.DataFrame(thrs).round(3).to_string(index=False))
print('\nDesc-only\n', desc[desc['index'].isin(DESCR_ONLY + ['PRCPTOT'])].round(2).to_string(index=False))
print('\nmax hr_var_ratio rows\n', T_cal.sort_values('hr_var_ratio')[['city','index','hr_var_ratio','p_mk','p_hr']].head(4).round(3))
