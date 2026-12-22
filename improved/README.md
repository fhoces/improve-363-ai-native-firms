# AI-Native Firms (Kim and Koning, 2026): code for the main firm-size regression

Code written from the paper (INSEAD Working Paper 2026/46/STR, also HBS Working Paper 26-090, June 9, 2026) for
Table 2, Y Combinator sample: the AI Startup coefficient on log employees in January 2025 with batch x industry group
fixed effects and HC1 errors (published: -0.282, s.e. 0.052, 2,233 firms; "25% smaller"). The authors published no
code and no data. Written by the census project on 18 December 2026 and checked a second time on 21 December 2026.
The full account is in [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

## What runs and what does not

- The YC roster block runs on the public roster (github.com/yc-oss/api). It gives the printed 2,891 firms, but 861
  AI-tagged firms against 990 printed. A wider reading of the tag rule (`--tags word`) gives exactly 990
  (out/ai_tag_rule.txt). It is a switch, not the default.
- The PitchBook merge, the Revelio employee count and the regression are code only. PitchBook and Revelio Labs are
  commercial; the code was run only on tiny made-up files (test/RESULT.txt, passed or failed only).

## Scripts (run from this folder)

| script | does | input | output |
|---|---|---|---|
| code/00_fetch_yc.py [commit] | downloads companies/all.json at a pinned commit (default c88ff492, 2025-04-17) | the web | inputs/yc_all_<commit8>.json, a line in inputs/SOURCES.tsv |
| code/01_yc_roster.py inputs/yc_all_c88ff492.json [out] [--tags exact] | keeps batches W20 to F24, flags AI from the tags | the roster file | out/yc_roster.csv, roster lines of out/checks.txt |
| code/check_ai_tag_rule.py inputs/yc_all_c88ff492.json | compares the two tag rules with the printed count and Figure 1 | the roster file | out/ai_tag_rule.txt |
| code/02_pitchbook_merge.py out/yc_roster.csv PITCHBOOK.csv out [--norm host] | merges by normalized website, keeps firms with an IndustryGroup | roster, PitchBook export | out/yc_pitchbook.csv |
| code/03_revelio_count.py out/yc_pitchbook.csv REVELIO.csv out [--ref-start --ref-end] | counts workers active in January 2025, zero when none | merged firms, Revelio positions | out/yc_workforce.csv |
| code/04_table2.py out/yc_workforce.csv out [--outcome] [--industry] [--suffix] | Table 2 columns (1) levels, (2) log, (3) Poisson | workforce file | out/table2<suffix>.csv |
| test/run_test.py | writes made-up files with a planted effect (test/madeup_*.csv, not kept in the repository), runs 02 to 04 in a temporary folder, deletes the outputs | none | test/madeup_*.csv, test/RESULT.txt |

## Input layouts

- PitchBook company export (CSV): pb_company_id, website, linkedin_url, industry_group (PitchBook IndustryGroup,
  41 groups). One line per company. A first line starting with # is skipped; # inside a value is kept.
- Revelio positions export (CSV): linkedin_url (the company page, as PitchBook gives it), user_id, startdate,
  enddate (empty when the position is current). One line per position.

## Switches

- --tags exact|word (01): the AI flag. exact: a tag is "Artificial Intelligence" or "AI". word: a tag contains the word AI.
- --norm host|hostpath (02): website key. Paper PDF p. 10 give no rule.
- --ref-start, --ref-end (03): the January 2025 window. Paper PDF p. 12 say only "as of January 2025".
- --outcome employees|yc_team_size (04): yc_team_size gives Table A4 columns (1) and (2) (YC self-reported team size).
- --industry industry_group|yc_industry|yc_subindustry (04): the YC fields are public stand-ins for PitchBook's
  groups. They were not used: whether they may stand in is a decision still open in the census project.

## How to get each input

- YC roster: public, github.com/yc-oss/api (the repository states no licence; the file is not redistributed).
- PitchBook company data: commercial licence from PitchBook (Morningstar).
- Revelio Labs positions: commercial licence from Revelio Labs.

## Other files

- out/choices.tsv: every choice the paper does not settle. out/checks.txt: each pair of numbers and the verdict.
- out/yc_roster.csv is made by 01 and is not included, since the source states no licence.
