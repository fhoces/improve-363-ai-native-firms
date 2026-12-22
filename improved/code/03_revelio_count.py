"""Employee count per firm on the reference date from a Revelio positions export (paper PDF pp. 10 and 12).

Inputs: <out>/yc_pitchbook.csv (02) and a Revelio positions CSV with columns
  linkedin_url (company page, as in PitchBook), user_id, startdate, enddate (empty = still in the position).
Output: <out>/yc_workforce.csv with employees (zero imputed for firms with no matched worker, paper PDF p. 10).
Switches: --ref-start, --ref-end (default 2025-01-01 and 2025-01-31): a worker counts when the position started
  on or before ref-end and did not end before ref-start. The paper states only "as of January 2025".
Usage: python3 code/03_revelio_count.py yc_pitchbook.csv revelio_positions.csv out_dir
"""
import argparse, os, re
import pandas as pd


def read_input(path):
    """Read a CSV, skipping a first line that starts with '#' (the made-up header); '#' elsewhere is kept."""
    with open(path) as f:
        first = f.readline()
    return pd.read_csv(path, skiprows=1 if first.startswith("#") else 0)


def li_key(u):
    if not isinstance(u, str) or not u.strip():
        return None
    u = re.sub(r"^[a-z]+://", "", u.strip().lower())
    u = re.sub(r"^([a-z]{2,3}\.)?(www\.)?", "", u)
    return u.split("?")[0].rstrip("/") or None


def count(firms, pos, ref_start="2025-01-01", ref_end="2025-01-31"):
    p = pos.copy()
    p["li"] = p.linkedin_url.map(li_key)
    s = pd.to_datetime(p.startdate, errors="coerce"); e = pd.to_datetime(p.enddate, errors="coerce")
    active = (s <= pd.Timestamp(ref_end)) & (e.isna() | (e >= pd.Timestamp(ref_start)))
    n = p[active].groupby("li").user_id.nunique().rename("employees")
    f = firms.copy(); f["li"] = f.linkedin_url.map(li_key)
    f = f.merge(n, left_on="li", right_index=True, how="left")
    f["employees"] = f.employees.fillna(0).astype(int)
    return f


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("firms"); a.add_argument("positions"); a.add_argument("out")
    a.add_argument("--ref-start", default="2025-01-01"); a.add_argument("--ref-end", default="2025-01-31")
    x = a.parse_args()
    f = count(read_input(x.firms), read_input(x.positions), x.ref_start, x.ref_end)
    f.to_csv(os.path.join(x.out, "yc_workforce.csv"), index=False)
    pos = read_input(x.positions)
    print("firms without a LinkedIn address (counted as zero employees):", int(f.li.isna().sum()))
    print("positions not counted, start date missing or unreadable:", int(pd.to_datetime(pos.startdate, errors="coerce").isna().sum()))
    print("positions with an unreadable end date (treated as current):",
          int((pd.to_datetime(pos.enddate, errors="coerce").isna() & pos.enddate.notna()).sum()))
    print("firms:", len(f), "with at least one employee:", int((f.employees > 0).sum()), "(paper: 2,786 and 2,233)")
