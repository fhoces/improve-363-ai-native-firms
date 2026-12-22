"""Which reading of the AI tag rule gives the paper's own numbers? A diagnostic: it changes no output of the chain.

Compares the two rules of 01_yc_roster.py (exact, word) with the printed 990 AI firms (Section 3.1.1, PDF p. 10) and with
the share of AI startups by batch in Figure 1, Panel A (PDF p. 31). The figure prints no values: FIG1 was measured from the
plotted line in the PDF (vector coordinates against the axis ticks at 0 and 70). The figure is on the 2,786 firms matched to
PitchBook and ours on the 2,891 of the roster, so small gaps are expected.
Usage: python3 code/check_ai_tag_rule.py inputs/yc_all_c88ff492.json [out_dir]
"""
import importlib, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "code"))
roster = importlib.import_module("01_yc_roster")
Y0, Y70 = 273.1816, 120.3765  # vertical position of the ticks 0 and 70
LINE = [233.67, 245.22, 239.91, 232.25, 227.05, 200.09, 168.14, 148.00, 148.97, 131.99, 140.65]  # W20 to F24
FIG1 = dict(zip(roster.BATCHES, [70 * (Y0 - y) / (Y0 - Y70) for y in LINE]))

if __name__ == "__main__":
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out")
    ex, wd = roster.build(sys.argv[1], "exact"), roster.build(sys.argv[1], "word")
    L = [f"AI firms | exact {ex.ai.sum()} | word {wd.ai.sum()} | paper 990 | firms {len(ex)}, paper 2,891",
         "share of AI firms by batch, percent | exact | word | Figure 1, Panel A (measured)"]
    se, sw = 100 * ex.groupby("batch").ai.mean(), 100 * wd.groupby("batch").ai.mean()
    L += [f"{b} | {se[b]:.1f} | {sw[b]:.1f} | {FIG1[b]:.1f}" for b in roster.BATCHES]
    L.append(f"largest gap to Figure 1, points | exact {max(abs(se[b]-FIG1[b]) for b in FIG1):.1f} | word {max(abs(sw[b]-FIG1[b]) for b in FIG1):.1f}")
    open(os.path.join(out, "ai_tag_rule.txt"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))
