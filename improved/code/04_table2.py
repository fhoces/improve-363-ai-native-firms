"""Table 2 columns (1) to (3), YC sample: AI Startup on firm size with batch x industry group fixed effects, HC1
(equation (1), paper PDF p. 14; HC1, PDF p. 14; log excludes zero employees, PDF p. 39; Poisson drops singleton
cells, Table 2 notes). Also Table A4 columns (1) and (2) with --outcome yc_team_size.

Input: <out>/yc_workforce.csv (03). Output: <out>/table2<suffix>.csv and the lines printed.
Switches: --outcome employees|yc_team_size; --industry industry_group|yc_industry|yc_subindustry
  (yc_* are stand-ins for PitchBook's groups, only after the project lead's ruling).
Usage: python3 code/04_table2.py yc_workforce.csv out_dir [--outcome employees] [--industry industry_group]
"""
import argparse, os
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import statsmodels.api as sm


def fit(df, outcome="employees", industry="industry_group"):
    d = df.dropna(subset=[outcome, industry, "batch", "ai"]).copy()
    print("firms dropped, missing outcome, industry, batch or AI flag:", len(df) - len(d))
    d["cell"] = d.batch.astype(str) + "|" + d[industry].astype(str)
    res = {}
    lev = smf.ols(f"{outcome} ~ ai + C(cell)", data=d).fit(cov_type="HC1")
    res["levels"] = (lev.params["ai"], lev.bse["ai"], int(lev.nobs), lev.rsquared, d.loc[d.ai == 0, outcome].mean())
    dl = d[d[outcome] > 0].copy(); dl["ly"] = np.log(dl[outcome])
    lg = smf.ols("ly ~ ai + C(cell)", data=dl).fit(cov_type="HC1")
    res["log"] = (lg.params["ai"], lg.bse["ai"], int(lg.nobs), lg.rsquared, np.nan)
    sizes = d.cell.map(d.cell.value_counts())
    dp = d[sizes > 1]
    try:
        po = smf.glm(f"{outcome} ~ ai + C(cell)", data=dp, family=sm.families.Poisson()).fit(cov_type="HC1")
        res["poisson"] = (po.params["ai"], po.bse["ai"], int(po.nobs), np.nan, np.nan)
    except Exception as e:  # report, do not stop the table
        print("Poisson column failed:", repr(e))
        res["poisson"] = (np.nan, np.nan, len(dp), np.nan, np.nan)
    return res


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("workforce"); a.add_argument("out")
    a.add_argument("--outcome", default="employees", choices=["employees", "yc_team_size"])
    a.add_argument("--industry", default="industry_group", choices=["industry_group", "yc_industry", "yc_subindustry"])
    a.add_argument("--suffix", default="")
    x = a.parse_args()
    r = fit(pd.read_csv(x.workforce), x.outcome, x.industry)
    t = pd.DataFrame(r, index=["coef", "se", "n", "r2", "nonai_mean"]).T
    t["exp_minus_1"] = np.exp(t.coef) - 1
    t.to_csv(os.path.join(x.out, f"table2{x.suffix}.csv"))
    print(t.to_string())
