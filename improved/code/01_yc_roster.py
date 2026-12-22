"""Build the YC roster of the paper: batches W20 to F24, AI flag from the tags (paper PDF pp. 9-10).

Input: inputs/yc_all_<commit8>.json (from 00_fetch_yc.py). Output: out/yc_roster.csv and roster lines in out/checks.txt.
Switch --tags: 'exact' (default: one tag is "artificial intelligence" or "ai", the words of Section 3.1.1) or 'word'
  (any tag that contains the word "ai" or "artificial intelligence", so "Generative AI" and "AI Assistant" count too).
  code/check_ai_tag_rule.py compares the two with the paper's printed count and Figure 1.
Usage: python3 code/01_yc_roster.py inputs/yc_all_c88ff492.json [out_dir] [--tags exact]
"""
import argparse, json, os, re
import pandas as pd

BATCHES = ["W20", "S20", "W21", "S21", "W22", "S22", "W23", "S23", "W24", "S24", "F24"]
SEASON = {"W": "Winter", "S": "Summer", "F": "Fall"}
LONG = {f"{SEASON[b[0]]} 20{b[1:]}": b for b in BATCHES}
# Paper: tags include "artificial-intelligence" or "ai". YCAPI lists display names; the tag files
# tags/artificial-intelligence.json and tags/ai.json correspond to these two display names.
AI_TAGS = {"artificial intelligence", "artificial-intelligence", "ai"}


def is_ai(tags, rule="exact"):
    tags = [t.lower() for t in tags]
    if rule == "exact":
        return any(t in AI_TAGS for t in tags)
    return any(re.search(r"\bai\b|artificial[ -]intelligence", t) for t in tags)


def build(path, rule="exact"):
    d = json.load(open(path))
    rows = []
    for x in d:
        b = x.get("batch")
        b = LONG.get(b, b)
        if b not in BATCHES:
            continue
        rows.append({"yc_id": x["id"], "name": x.get("name"), "website": x.get("website"), "batch": b,
                     "ai": int(is_ai(x.get("tags") or [], rule)), "yc_industry": x.get("industry"),
                     "yc_subindustry": x.get("subindustry"), "yc_team_size": x.get("team_size")})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("roster_json")
    a.add_argument("out", nargs="?", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out"))
    a.add_argument("--tags", default="exact", choices=["exact", "word"])
    x = a.parse_args()
    r = build(x.roster_json, x.tags)
    r.to_csv(os.path.join(x.out, "yc_roster.csv"), index=False)
    n, k = len(r), int(r.ai.sum())
    rule = "" if x.tags == "exact" else " (--tags word)"
    new = [f"roster firms, batches W20 to F24{rule} | ours {n} | paper 2,891 (PDF p. 9, Table A3) | {'match' if n == 2891 else 'miss'}\n",
           f"roster AI-tagged firms{rule} | ours {k} ({100*k/n:.1f} percent) | paper 990 (34.2 percent, PDF p. 10) | {'match' if k == 990 else 'miss (diagnostic, no tuning)'}\n",
           f"roster non-AI firms{rule} | ours {n-k} | paper 1,901 (PDF p. 10) | {'match' if n-k == 1901 else 'miss'}\n"]
    path = os.path.join(x.out, "checks.txt")
    old = open(path).readlines() if os.path.exists(path) else []
    own = {l.split(" | ")[0] for l in new}  # a second run replaces its own lines
    open(path, "w").writelines(new + [l for l in old if l.split(" | ")[0] not in own])
    print(n, k)
    print(r.groupby("batch").agg(firms=("ai", "size"), ai=("ai", "sum")).reindex(BATCHES).to_string())
