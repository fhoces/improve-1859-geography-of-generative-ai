# Improvement of "Job Creation and Local Economic Development 2024: The Geography of Generative AI" (OECD, 2024)

OECD Publishing, Paris, November 2024, https://doi.org/10.1787/83325127-en (Chapter 3).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the report
by the census project, that rebuilds the US value of Figure 3.10 (share of employment highly exposed to generative AI now or in the near future,
2023) from two public files, with checks and planted errors. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The report**: https://doi.org/10.1787/83325127-en. The OECD published no code and no data file for its exposure estimates. Section 2 of the
  report in this repository lists the places searched.
- **Occupation exposure ratings** (Eloundou, Manning, Mishkin and Rock, public): https://github.com/openai/GPTs-are-GPTs, file `data/occ_level.csv`.
- **Employment by state and occupation**: US Bureau of Labor Statistics, Occupational Employment and Wage Statistics, May 2023, state file
  `oesm23st.zip`, https://www.bls.gov/oes/tables.htm (the site refuses scripts: download it in a browser).

Checksums of both files are in `improved/inputs/SOURCES.tsv`.

## Running

Python 3 with pandas and openpyxl. From `improved/`, with `occ_level.csv` in `inputs/eloundou/` and `oesm23st.zip` in `inputs/oews/`:

    python3 code/run_all.py inputs out        # crosswalk, shares by state, the US value (out/result.txt)
    python3 test/test_build.py inputs out     # checks and planted errors (out/checks.txt)
    python3 code/diagnostics.py inputs out    # one choice changed at a time, after the result (out/diagnostics.tsv)
