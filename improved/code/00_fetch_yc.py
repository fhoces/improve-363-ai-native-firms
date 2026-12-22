"""Fetch the public Y Combinator roster (github.com/yc-oss/api, companies/all.json) at a pinned commit.

Writes inputs/yc_all_<commit8>.json and appends a line to inputs/SOURCES.tsv (address, date, sha256, commit).
Usage: python3 code/00_fetch_yc.py [commit]
"""
import datetime, hashlib, os, sys, urllib.request

DEFAULT = "c88ff4927c973f5792a9eeb2468eb63946025e4a"  # 2025-04-17
COMMIT = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
NOTE = "daily snapshot of 2025-04-17 (commit date 2025-04-17T00:54:57Z)" if COMMIT == DEFAULT else "snapshot of the commit named"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
url = f"https://raw.githubusercontent.com/yc-oss/api/{COMMIT}/companies/all.json"
out = os.path.join(HERE, "inputs", f"yc_all_{COMMIT[:8]}.json")
data = urllib.request.urlopen(url, timeout=120).read()
open(out, "wb").write(data)
sha = hashlib.sha256(data).hexdigest()
src = os.path.join(HERE, "inputs", "SOURCES.tsv")
new = not os.path.exists(src)
with open(src, "a") as f:
    if new:
        f.write("file\taddress\tdate_fetched\tsha256\tcommit\tnote\n")
    f.write(f"{os.path.basename(out)}\t{url}\t{datetime.date.today()}\t{sha}\t{COMMIT}\t"
            f"yc-oss/api {NOTE}; repository states no licence\n")
print(out, len(data), sha)
