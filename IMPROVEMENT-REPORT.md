# Improvement report: AI-Native Firms

| | |
|---|---|
| Study | AI-Native Firms |
| Authors | Hyunjin Kim and Rembrand Koning, 2026 |
| Version used | INSEAD Working Paper 2026/46/STR, June 9, 2026, https://www.insead.edu/faculty-research/publications/working-papers/ai-native-firms. The Harvard Business School edition (Working Paper 26-090, same date) prints the same numbers |
| Census score before | 3 of 7: method described in detail; no code or data published |
| Census score after | 4 of 7: code written by the census project, not run on the authors' data; mark "our code" |
| Date | 18 December 2026 (searches, code, checks); 21 December 2026 (second check, corrections, this report) |
| Done by | Claude Opus 5.5 (searches, plan and code) and Claude Opus 5.6 (second check, corrections, report), under the census project's improvement protocol |
| Cost | 7.98 dollars at API list prices: 6.39 for the plan, code and checks of 18 December and 1.59 for the second check of 21 December |

## 1. Summary
The paper compares startups that tag themselves as AI with other startups of the same cohort and industry, and finds
that they are 25 percent smaller (Table 2, column 2: -0.282 in logs, standard error 0.052, 2,233 firms). The authors
published no code and no data. This work adds Python code from the public list of Y Combinator startups to that table,
which moves the study from 3 to 4 of 7: code now exists, but the regression cannot be run without two commercial
databases.

## 2. What the authors published
The paper only. It names the public source of the startup list (github.com/yc-oss/api). It has no data or code
statement. Places searched on 18 December 2026:

- GitHub: a search on the title, and the repositories of one author. Nothing for this paper. No account was identified
  for the other author.
- OSF and Harvard Dataverse: no deposit for this paper. Zenodo: four results, none by the authors.
- openICPSR: did not answer (server error), so it was not searched.
- One author's web page: the abstract and one link, to the SSRN copy. No data or code.
- The other author's page leads to a Harvard Business School profile, which refused the script. It was not read.
- The Harvard Business School edition: no data or code statement.
- SSRN: an edition is there. It was not opened, under the project's rules.

## 3. What was improved
- `code/00_fetch_yc.py` and `code/01_yc_roster.py` download a dated copy of the public list and build the starting
  sample: 11 batches, Winter 2020 to Fall 2024, with the AI flag. These run on real data.
- `code/02_pitchbook_merge.py` matches the startups to PitchBook by website and keeps those with an industry group.
- `code/03_revelio_count.py` counts each startup's employees in January 2025 from Revelio Labs job records. It gives
  zero to startups with no match, as the paper does.
- `code/04_table2.py` estimates equation (1) in levels, in logs and by Poisson, with batch by industry fixed effects
  and HC1 standard errors.
- `code/check_ai_tag_rule.py` compares two readings of the AI tag rule with the paper's own numbers (section 4).

## 4. How it was checked
The census project's agents ran the checks on 18 December and again on 21 December 2026. The second run gave the same
files, byte for byte, before any change.

| Check | Ours | Printed | Result |
|---|---|---|---|
| Startups in the 11 batches (Table A3) | 2,891 | 2,891 | passed |
| AI-tagged startups (Section 3.1.1, PDF p. 10) | 861 | 990 | failed |
| Same, any tag with the word AI (a switch) | 990 | 990 | passed, but found after the miss |
| Matched to PitchBook (Table A3) | not run | 2,786 | needs PitchBook |
| With at least one employee (Table A3) | not run | 2,233 | needs Revelio Labs |
| Main output: Table 2, column 2 | not run | -0.282 (0.052) | needs both |

- **The AI count.** The paper counts a startup as AI if its tags include "artificial-intelligence" or "ai". Read as
  exact tags, that gives 861. If any tag with the word AI counts, such as "Generative AI" or "AI Assistant", the same
  file gives exactly 990. This wider reading also follows Figure 1, Panel A in every batch, within 1.0 percentage point.
  The exact reading is off by up to 10.3 points. The figure prints no values, so they were measured from its line. The
  wider reading was found by trying other rules after the first one missed. It is a switch, not the default, until the
  project lead decides.
- **Test on made-up files: passed, 19 of 19 checks.** The steps from the merge to the table finish and recover a planted
  effect. The log column and its standard error equal a computation by hand. Every switch changes what it should. No
  estimate from the made-up files is kept, and the made-up files themselves are not kept: `test/run_test.py` writes them
  again at each run.
- **Corrected on 21 December 2026.** Two startups that listed pages on the same shared site, such as github.com, could
  both be matched to the company that owns the site. They are now dropped as ambiguous (four startups on the list).
  Losses in the merge, unreadable dates, missing values and a failed Poisson fit are now printed. Before, they passed in
  silence. A second run no longer repeats lines in `out/checks.txt`, and a download of another date is no longer labelled
  with the default date. Four of the 19 checks fail on the earlier code. The corrections do not change the list or its
  counts. The main output has no value of ours to move.

## 5. What it does not do
- It does not reproduce the 25 percent. No regression was run on real data.
- It does not cover the paper's second sample, 47,007 US startups from PitchBook, where the effect is 12 percent
  (Table 2, column 5). It also leaves out the results on job mix, hierarchy and funding.
- The paper does not say that the Y Combinator sample is limited to US firms.
- **A run on public data only is possible and was not done.** The public list has each startup's own report of its team
  size and Y Combinator's own industry labels. They could stand in for the Revelio count and the PitchBook industries.
  Whether to accept them is a decision still open for the project lead, so this counts for nothing in the score. The
  paper itself suggests that such a run would miss the main number: with self-reported team size it finds -0.147, not
  -0.282 (Table A4, column 2).

## 6. Choices the paper does not state
All 12 are in `out/choices.tsv`, with the page and the reason. The ones that matter most:

- Date of the startup list: 17 April 2025. The paper gives no date. The daily copies of 16 to 24 April 2025 are the ones
  found with 2,891 startups.
- AI tag rule: exact tags. Switch: `--tags word` (section 4).
- Website match: the host name only. Switch: `--norm hostpath`. With the default, a single startup that lists a page on
  a shared site can still be matched to the site's owner.
- Employed in January 2025: a job that overlaps any day of the month. Switches: `--ref-start` and `--ref-end`.
- Poisson: batch by industry cells with one firm are dropped, as the note to Table 2 says.

## 7. How to get the data
- Y Combinator list: public, github.com/yc-oss/api. `code/00_fetch_yc.py` downloads the copy used. The source states no
  licence, so the file is not included here.
- PitchBook company records: commercial licence from PitchBook. Not obtained.
- Revelio Labs job records: commercial licence from Revelio Labs. Not obtained.

Whoever runs the code on the two databases can compare with Table 2 and Table A3. The main output matches if the log
coefficient is between -0.323 and -0.243.

## 8. How to run it
Python 3 with pandas, numpy and statsmodels. Run with Python 3.11.11, pandas 2.2.3, numpy 1.26.4 and statsmodels 0.14.6.

From the folder `improved/`:

```
mkdir -p inputs
python3 code/00_fetch_yc.py
python3 code/01_yc_roster.py inputs/yc_all_c88ff492.json
python3 code/check_ai_tag_rule.py inputs/yc_all_c88ff492.json
python3 test/run_test.py
python3 code/02_pitchbook_merge.py out/yc_roster.csv PITCHBOOK.csv out
python3 code/03_revelio_count.py out/yc_pitchbook.csv REVELIO.csv out
python3 code/04_table2.py out/yc_workforce.csv out
```

The first four commands after `mkdir` run without a licence. The test writes the made-up files `test/madeup_*.csv` and
its result `test/RESULT.txt`. The last three commands need the two databases. `README.md` gives the layout of the files
they expect.

## 9. Files
- The authors published no code or data, so there are no original materials to point to but the paper.
- Top folder: `README.md`, this report, `.gitignore`.
- improved/ (the files of this work): `README.md`; `code/`, the six scripts; `out/`, the choices, the checks and the
  comparison of tag rules; `test/`, the test on made-up files and its result (the made-up files are written by the test
  and are not kept); `inputs/SOURCES.tsv`, the address, date and checksum of the public list.
- Not included: the downloaded list of startups and the roster made from it (`out/yc_roster.csv`), because the source
  states no licence. `code/00_fetch_yc.py` downloads the list and `code/01_yc_roster.py` makes the roster.
