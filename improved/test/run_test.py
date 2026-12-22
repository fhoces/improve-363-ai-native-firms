"""Execution test on MADE-UP files: builds tiny made-up roster, PitchBook and Revelio files with a planted AI
effect, runs 02 to 04 in a temporary folder, and writes only 'passed' or 'failed' per check to test/RESULT.txt.
The temporary outputs are deleted; no estimate from made-up files is kept or printed.
Second part: hand-made cases for the tag rule, shared website keys, the switches and the estimator (its HC1 errors
recomputed by hand after taking out cell means).
The made-up files test/madeup_*.csv are written by this script at each run and are not kept in the repository.
Usage: python3 test/run_test.py
"""
import contextlib, importlib, io, json, os, subprocess, sys, tempfile, shutil
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = os.environ.get("CODE_DIR", os.path.join(HERE, "code")); TEST = os.path.join(HERE, "test")
HDR = "# MADE UP, FOR EXECUTION ONLY\n"
rng = np.random.default_rng(363)
PLANT = -0.30  # planted log effect of the AI flag

batches = ["W20", "S20", "W21", "S21", "W22", "S22", "W23", "S23", "W24", "S24", "F24"]
inds = ["Application Software", "Financial Software", "Healthcare Services", "Information Services"]
n = 1200
ro = pd.DataFrame({"yc_id": range(n), "name": [f"firm{i}" for i in range(n)],
                   "website": [f"https://www.Firm{i}.example.com/home?ref=yc" if i % 3 else f"firm{i}.example.com/" for i in range(n)],
                   "batch": rng.choice(batches, n), "ai": rng.integers(0, 2, n),
                   "yc_industry": "B2B", "yc_subindustry": "B2B -> Software", "yc_team_size": rng.integers(1, 30, n)})
pb_ok = ro.sample(frac=0.95, random_state=1)
pb = pd.DataFrame({"pb_company_id": pb_ok.yc_id + 10000, "website": [f"http://firm{i}.example.com" for i in pb_ok.yc_id],
                   "linkedin_url": [f"https://www.profiles.example/company/firm{i}/" for i in pb_ok.yc_id],
                   "industry_group": rng.choice(inds, len(pb_ok))})
pb.loc[pb.index[:10], "industry_group"] = np.nan  # ten with missing group: must be dropped
pb.loc[pb.index[20], "website"] = pb.loc[pb.index[20], "website"] + "/#/home"  # a '#' inside a value must be kept
pb = pd.concat([pb, pd.DataFrame({"pb_company_id": [99999], "website": ["unrelated.example.org"],
                                  "linkedin_url": ["x"], "industry_group": ["Other"]})])
# workers: firm size ~ exp(2.5 + PLANT*ai + cell noise); 20 percent of firms have no worker (zero imputed)
cell_fx = {(b, g): rng.normal(0, 0.3) for b in batches for g in inds}
grp = dict(zip(pb.pb_company_id - 10000, pb.industry_group))
pos = []
for _, r in ro.iterrows():
    if rng.random() < 0.2:
        continue
    g = grp.get(r.yc_id)
    mu = 2.5 + PLANT * r.ai + cell_fx.get((r.batch, g), 0.0) + rng.normal(0, 0.5)
    k = max(1, int(round(np.exp(mu))))
    for w in range(k):
        pos.append((f"https://profiles.example/company/firm{r.yc_id}", f"u{r.yc_id}_{w}", "2023-03-01", ""))
    pos.append((f"https://profiles.example/company/firm{r.yc_id}", f"left{r.yc_id}", "2022-01-01", "2024-06-30"))  # ended: not counted
    pos.append((f"https://profiles.example/company/firm{r.yc_id}", f"late{r.yc_id}", "2025-03-01", ""))  # started after: not counted
rv = pd.DataFrame(pos, columns=["linkedin_url", "user_id", "startdate", "enddate"])

for name, df in [("madeup_roster.csv", ro), ("madeup_pitchbook.csv", pb), ("madeup_revelio_positions.csv", rv)]:
    p = os.path.join(TEST, name)
    with open(p, "w") as f:
        f.write(HDR); df.to_csv(f, index=False)

checks = {}
tmp = tempfile.mkdtemp()
try:
    rp = os.path.join(tmp, "roster.csv"); ro.to_csv(rp, index=False)
    def run(args):
        return subprocess.run([sys.executable] + args, capture_output=True, text=True)
    r1 = run([os.path.join(CODE, "02_pitchbook_merge.py"), rp, os.path.join(TEST, "madeup_pitchbook.csv"), tmp])
    r2 = run([os.path.join(CODE, "03_revelio_count.py"), os.path.join(tmp, "yc_pitchbook.csv"), os.path.join(TEST, "madeup_revelio_positions.csv"), tmp])
    r3 = run([os.path.join(CODE, "04_table2.py"), os.path.join(tmp, "yc_workforce.csv"), tmp])
    checks["the three scripts finish without error"] = all(r.returncode == 0 for r in (r1, r2, r3))
    m = pd.read_csv(os.path.join(tmp, "yc_pitchbook.csv"))
    checks["merge keeps exactly the made-up firms with a PitchBook line and a group (url normalization works)"] = \
        set(m.yc_id) == set(pb.dropna(subset=["industry_group"]).pb_company_id - 10000) - {89999}
    w = pd.read_csv(os.path.join(tmp, "yc_workforce.csv"))
    has = set(rv.linkedin_url.str.extract(r"firm(\d+)")[0].astype(int))
    checks["zero imputed exactly for firms with no worker"] = set(w.loc[w.employees == 0, "yc_id"]) == set(w.yc_id) - has
    exp_counts = rv[~rv.user_id.str.startswith(("left", "late"))].assign(i=lambda d: d.user_id.str.extract(r"u(\d+)_")[0].astype(int)).groupby("i").size()
    ww = w[w.employees > 0].set_index("yc_id").employees
    checks["counts exclude positions ended before and started after January 2025"] = bool((ww == exp_counts.reindex(ww.index)).all())
    t = pd.read_csv(os.path.join(tmp, "table2.csv"), index_col=0)
    c, s = t.loc["log", "coef"], t.loc["log", "se"]
    checks["planted log effect inside the 95 percent interval of the log column"] = abs(c - PLANT) <= 1.96 * s
    checks["log column uses only firms with employees above zero"] = int(t.loc["log", "n"]) == int((w.employees > 0).sum())
    checks["levels column uses every merged firm"] = int(t.loc["levels", "n"]) == len(w)
    checks["poisson column has the same sign as the planted effect"] = t.loc["poisson", "coef"] < 0

    # second part: hand-made cases
    sys.path.insert(0, CODE)
    m1, m2, m3, m4 = (importlib.import_module(x) for x in ("01_yc_roster", "02_pitchbook_merge", "03_revelio_count", "04_table2"))
    quiet = lambda: contextlib.redirect_stdout(io.StringIO())
    def case(name, fn):
        try:
            with quiet():
                checks[name] = bool(fn())
        except Exception:
            checks[name] = False
    tags = [["AI"], ["Artificial Intelligence", "SaaS"], ["Generative AI"], ["Email", "Retail"], []]
    jp = os.path.join(tmp, "yc.json")
    json.dump([{"id": i, "batch": "W20" if i % 2 else "Winter 2020", "tags": t} for i, t in enumerate(tags)] +
              [{"id": 9, "batch": "W19", "tags": ["AI"]}], open(jp, "w"))
    case("tag rule 'exact' (default) counts only the two tags of the paper", lambda: list(m1.build(jp).ai) == [1, 1, 0, 0, 0])
    case("tag rule 'word' adds tags with the word AI and not Email or Retail", lambda: list(m1.build(jp, "word").ai) == [1, 1, 1, 0, 0])
    def twice():
        d = os.path.join(tmp, "o"); os.makedirs(d)
        for _ in range(2):
            run([os.path.join(CODE, "01_yc_roster.py"), jp, d])
        return len(open(os.path.join(d, "checks.txt")).readlines()) == 3
    case("a second run of 01 replaces its lines in checks.txt", twice)
    hr = pd.DataFrame({"yc_id": [1, 2, 3], "website": ["https://shared.example/a/x", "https://shared.example/b/y", "https://own.example"]})
    hp = pd.DataFrame({"pb_company_id": [1, 2], "website": ["shared.example", "own.example/about"], "industry_group": ["g", "g"], "linkedin_url": ["l1", "l2"]})
    case("two startups on one shared host are not merged to the host's own company", lambda: list(m2.merge(hr, hp).yc_id) == [3])
    case("switch --norm hostpath keeps the path", lambda: len(m2.merge(hr, hp, "hostpath")) == 0)
    def losses():
        log = {}; k = m2.merge(ro, pb, "host", log)
        return log["roster firms"] - log["roster firms without a website"] - log["roster firms dropped, key shared by two or more"] \
            - log["roster firms with a key and no PitchBook line"] - log["matched firms dropped, no industry group"] == len(k)
    case("every roster firm lost in the merge is counted", losses)
    fi = pd.DataFrame({"yc_id": [1], "linkedin_url": ["https://www.profiles.example/company/a/"]})
    po = pd.DataFrame({"linkedin_url": ["profiles.example/company/a"] * 3, "user_id": ["u", "u", "v"],
                       "startdate": ["2020-01-01", "2021-01-01", "2025-01-10"], "enddate": [None, "2025-01-05", None]})
    case("a worker with two positions counts once", lambda: m3.count(fi, po).employees[0] == 2)
    case("switch --ref-end moves the window", lambda: m3.count(fi, po, "2025-01-01", "2025-01-01").employees[0] == 1)
    def by_hand():
        d = w[w.employees > 0].copy(); d["c"] = d.batch + d.industry_group; d["y"] = np.log(d.employees)
        y, a = (d[v] - d.groupby("c")[v].transform("mean") for v in ("y", "ai"))
        b = (a * y).sum() / (a * a).sum(); e = y - b * a; N, K = len(d), d.c.nunique() + 1
        se = np.sqrt((a * a * e * e).sum() * N / (N - K)) / (a * a).sum(); g = m4.fit(w)["log"]
        return abs(g[0] - b) < 1e-8 and abs(g[1] - se) < 1e-8
    case("log column and its HC1 error equal a computation by hand", by_hand)
    def poisson():
        one = pd.DataFrame({"batch": ["W20"], "industry_group": ["alone"], "ai": [1], "employees": [500]})
        x, z = m4.fit(w)["poisson"], m4.fit(pd.concat([w, one]))["poisson"]
        return x[2] == z[2] and abs(x[0] - z[0]) < 1e-8
    case("Poisson column drops a cell with one firm", poisson)
    case("switches --outcome and --industry reach the regression",
         lambda: m4.fit(w, "yc_team_size", "yc_subindustry")["levels"][0] != m4.fit(w)["levels"][0])
finally:
    shutil.rmtree(tmp)

with open(os.path.join(TEST, "RESULT.txt"), "w") as f:
    f.write("Execution test on made-up files (header 'MADE UP, FOR EXECUTION ONLY'). Results as passed or failed only.\n")
    for k, v in checks.items():
        f.write(f"{'passed' if v else 'failed'}: {k}\n")
print(open(os.path.join(TEST, "RESULT.txt")).read())
