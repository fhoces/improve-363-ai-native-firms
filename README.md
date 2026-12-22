# Improvement of "AI-Native Firms" (Kim and Koning)

INSEAD Working Paper 2026/46/STR, June 9, 2026 (also Harvard Business School Working Paper 26-090, same date).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code,
written from the paper by the census project, for the main firm-size regression (Table 2, Y Combinator sample), with
checks on the public startup list and a test on made-up files. Everything is in `improved/`. It holds none of the
authors' materials and no input data. The code was not run on the authors' data, which the authors did not publish.

## Where to get the original materials

- **The paper**: https://www.insead.edu/faculty-research/publications/working-papers/ai-native-firms. The authors published
  no code and no data. Section 2 of the report lists the places searched.
- **Y Combinator startup list** (public): https://github.com/yc-oss/api, file `companies/all.json`. The source states no
  licence, so the file and the roster made from it are not included here. `improved/code/00_fetch_yc.py` downloads the
  copy used (commit c88ff492 of 17 April 2025) and `improved/code/01_yc_roster.py` makes the roster.
- **PitchBook company records**: commercial licence from PitchBook. Not obtained.
- **Revelio Labs job records**: commercial licence from Revelio Labs. Not obtained.

## Running

Python 3 with pandas, numpy and statsmodels. From `improved/`:

    mkdir -p inputs
    python3 code/00_fetch_yc.py                                  # downloads the startup list
    python3 code/01_yc_roster.py inputs/yc_all_c88ff492.json     # roster: 2,891 firms, 861 AI-tagged
    python3 code/check_ai_tag_rule.py inputs/yc_all_c88ff492.json  # two readings of the AI tag against the paper
    python3 test/run_test.py                                     # test on made-up files (writes test/madeup_*.csv)

The made-up files are written by the test and are not kept in the repository. The last three steps of the report
(merge, employee count, regression) need the PitchBook and Revelio files. Their layout is in `improved/README.md`.
