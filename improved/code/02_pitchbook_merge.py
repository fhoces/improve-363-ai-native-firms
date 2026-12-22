"""Merge the YC roster to a PitchBook company export by normalized website (paper PDF p. 10, Table A3).

Inputs: out/yc_roster.csv (01_yc_roster.py) and a PitchBook export CSV with columns
  pb_company_id, website, linkedin_url, industry_group  (IndustryGroup, 41 groups, paper PDF p. 13).
Output: <out>/yc_pitchbook.csv, firms matched with a non-missing industry_group (paper: 2,786).
Switch --norm: 'host' (default: lower case, drop scheme, 'www.', path, query, trailing slash) or 'hostpath'
  (keep the path). The paper does not state its rule.
A key shared by two or more firms, on either side, is ambiguous and dropped (two startups that both list github.com would
otherwise both become the company GitHub). Every loss is counted in the printed lines.
Usage: python3 code/02_pitchbook_merge.py roster.csv pitchbook.csv out_dir [--norm host]
"""
import argparse, os, re
import pandas as pd


def read_input(path):
    """Read a CSV, skipping a first line that starts with '#' (the made-up header); '#' elsewhere is kept."""
    with open(path) as f:
        first = f.readline()
    return pd.read_csv(path, skiprows=1 if first.startswith("#") else 0)


def norm_url(u, mode="host"):
    if not isinstance(u, str) or not u.strip():
        return None
    u = u.strip().lower()
    u = re.sub(r"^[a-z]+://", "", u)
    u = re.sub(r"^www\d?\.", "", u)
    u = u.split("?")[0].split("#")[0]
    host, _, path = u.partition("/")
    if mode == "host":
        return host.rstrip(".") or None
    return (host + ("/" + path if path else "")).rstrip("/") or None


def merge(roster, pb, mode="host", log=None):
    log = {} if log is None else log
    r = roster.copy(); p = pb.copy()
    r["url_key"] = r.website.map(lambda u: norm_url(u, mode))
    p["url_key"] = p.website.map(lambda u: norm_url(u, mode))
    log["roster firms"] = len(r)
    log["roster firms without a website"] = int(r.url_key.isna().sum())
    log["PitchBook lines without a website"] = int(p.url_key.isna().sum())
    r = r.dropna(subset=["url_key"]); p = p.dropna(subset=["url_key"])
    log["roster firms dropped, key shared by two or more"] = int(r.url_key.duplicated(keep=False).sum())
    log["PitchBook lines dropped, key shared by two or more"] = int(p.url_key.duplicated(keep=False).sum())
    r = r.drop_duplicates("url_key", keep=False); p = p.drop_duplicates("url_key", keep=False)  # ambiguous keys dropped
    m = r.merge(p.drop(columns=["website"]), on="url_key", how="inner")
    log["roster firms with a key and no PitchBook line"] = len(r) - len(m)
    ok = m.industry_group.notna() & (m.industry_group.astype(str).str.strip() != "")
    log["matched firms dropped, no industry group"] = int((~ok).sum())
    return m[ok]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("roster"); a.add_argument("pitchbook"); a.add_argument("out")
    a.add_argument("--norm", default="host", choices=["host", "hostpath"])
    x = a.parse_args()
    log = {}
    m = merge(read_input(x.roster), read_input(x.pitchbook), x.norm, log)
    m.to_csv(os.path.join(x.out, "yc_pitchbook.csv"), index=False)
    for k, v in log.items():
        print(f"{k}: {v}")
    print("matched with industry group:", len(m), "(paper: 2,786)")
