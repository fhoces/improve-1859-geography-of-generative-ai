# Improvement report: the US share of jobs highly exposed to generative AI (OECD 2024)

| | |
|---|---|
| Study | Job Creation and Local Economic Development 2024: The Geography of Generative AI |
| Authors | OECD, 2024 (Chapter 3 by Agustin Basauri) |
| Version used | OECD report of November 2024, https://doi.org/10.1787/83325127-en |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 5 of 6: the chain runs from public files and the main number lies 1.4 percent below a target read off a figure, within the 10 percent of the census match rule since 29 December 2026; mark "target read off a figure". Filed at 4 on 28 December 2026 under the rule fixed before the run, which also asked for rounding; raised to 5 on 29 December 2026 by a ruling of the project lead (see section 4) |
| Date | 28 December 2026 |
| Done by | Claude Opus, under the census project's improvement protocol |
| Cost | 4.05 dollars at API list prices: 1.92 for the searches, the code and its checks and 2.13 for the second check and this repository |

## 1. Summary
The report published no code or data for its estimates of exposure to generative AI. This improvement rebuilds the US value of Figure 3.10 from two public files: the occupation ratings of Eloundou, Manning, Mishkin and Rock and the BLS employment counts by state and occupation for May 2023. The chain runs and gives 42.4 percent of US employment highly exposed now or in the near future, against about 43 read off the figure: inside the 4 percent band but rounding to 42. The rule fixed before the run counted that as a miss. On 29 December 2026 the project lead ruled that when a target is read off a figure with no printed digits, the 4 percent band alone decides, so the number counts as a match and the study is at level 5.

## 2. What the authors published
The report (192 pages) and its web page. No code, no data file, and no StatLink address in the PDF. Places searched for the score on 22 and 23 December 2026: the publisher's page and its "Support materials" page (refused the script), the country notes (refused), Crossref, GitHub, Zenodo, OSF and openICPSR (server errors), Harvard Dataverse (refused), Hugging Face, DataCite, two web searches. Searched again on 28 December 2026: three web searches for a StatLink or a data table of Figure 3.10 (none found) and the full report on oecd-ilibrary.org (refused the script). The OECD usually posts the values of each figure as a spreadsheet behind a StatLink on the web version of a report; that page could not be opened by script.

## 3. What was improved
Code of ours (folder `code/`) that goes from the occupation file of Eloundou et al. and the BLS state file to the share of employment in highly exposed occupations, for each of the 50 states and the District of Columbia and for the country. Every choice the report leaves open is a named switch in `code/settings.json`. A separate script (`code/diagnostics.py`) changes one switch at a time, after the result, to show which choices move the number.

## 4. How it was checked
- Main number: ours 42.39, the figure about 43 (vector reading 42.7). Inside the 4 percent band, but it rounds to 42: a miss under the rule fixed before the run, a match under the ruling of the project lead of 29 December 2026 (for a target read off a figure with no printed digits, the 4 percent band alone decides).
- Wyoming: ours 33.91, figure about 33.8. Passed.
- District of Columbia: ours 68.65, figure about 68.9. Passed.
- Lowest region: ours Mississippi (33.88), the figure names Wyoming (ours 33.91, 0.03 points higher). Failed.
- 51 regions; 98.7 percent of published employment has a score; employment of detailed occupations never exceeds a state's total. Passed.
- Four planted errors (exposure now in place of near future, unweighted mean over regions on a made-up file, broad groups counted with detailed occupations, a wrong merge key) were each caught. The second check found that the wrong merge key had been caught only because the test blanked every link that was not a direct code match: with the real link, the fallback rules gave 96.4 percent coverage and passed. A check was added (at least 90 percent of employment linked by a direct code match; ours 92.8), which catches it. The main number did not move.
- A run from a clean copy gave the same files.
- Diagnostics after the result, not used for the level: "at least 50 percent" in place of "more than 50 percent" gives 43.17; the state total as denominator 41.56; an unweighted mean of states 41.38; the GPT-4 ratings 53.69 (far from the figure, which supports the human ratings).

## 5. What it does not do
It does not rebuild the other 35 countries or the OECD-wide figures, which need national labour force surveys (some by licence). It does not rebuild Figure 3.15 (US metropolitan 43.1 and non-metropolitan 32), which needs the BLS file by metropolitan area. It does not show how the authors linked occupations: our link is a stand-in.

## 6. Choices the paper does not state
Rating set (human ratings, from Box 3.4); threshold strictly above 50 percent ("exceed", the method box; the report's summary says "at least 50%" instead); the link from O*NET occupations to BLS codes (direct where the codes agree, a mean over the codes beneath an aggregate code, "All Other" codes dropped); suppressed counts and territories dropped; denominator = employment with a score; country value pooled over states. Details and alternatives: `out/choices.tsv`. Among the readings the report allows, the threshold, the denominator and the weighting each move the number by about one point (43.17, 41.56, 41.38); the GPT-4 ratings would move it by 11 points (53.69).

## 7. How to get the data
- Eloundou et al., occupation file `data/occ_level.csv`, public repository https://github.com/openai/GPTs-are-GPTs.
- BLS, Occupational Employment and Wage Statistics, May 2023, state file `oesm23st.zip`, https://www.bls.gov/oes/tables.htm. The site refuses scripts: download it in a browser.
The repository holds no data. `inputs/SOURCES.tsv` lists each file with its checksum.

## 8. How to run it
Python 3.11 with pandas and openpyxl. From the folder `improved/`, put the two files in `inputs/eloundou/` and `inputs/oews/`, then:
`python3 code/run_all.py inputs out`, `python3 test/test_build.py inputs out`, and for the diagnostics `python3 code/diagnostics.py inputs out`.

## 9. Files
`code/` (settings, the build, the diagnostics), `test/` (checks and planted errors; the values read off the figure are here only), `out/` (crosswalk, shares by state, result, checks, choices, diagnostics), `log/frozen.txt` (the plan written before the first run), `inputs/SOURCES.tsv` (addresses and checksums of the two input files).

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 5 of 6, does not change. The main number, 42.39 against about 43 (1.4 percent below), matches under this rule without the earlier ruling on targets read off a figure, since no result needs to round to the printed digits.
