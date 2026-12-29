"""Diagnostics run AFTER the frozen result: one setting changed at a time. Not used for the level.
python3 code/diagnostics.py <inputs folder> <out folder>"""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import exposure as ex

inp, out = Path(sys.argv[1]), Path(sys.argv[2])
base = json.loads((Path(__file__).resolve().parent / "settings.json").read_text())
occ = pd.read_csv(inp / "eloundou" / "occ_level.csv")
oews = ex.read_oews(inp / "oews" / "oesm23st.zip", base["oews_zip_member"])
det = oews[oews.O_GROUP == "detailed"][["OCC_CODE", "OCC_TITLE"]].drop_duplicates("OCC_CODE")
variants = [("frozen", {}), ("GPT-4 ratings (dv_rating_gamma)", {"rating_column": "dv_rating_gamma"}),
            ("threshold >= 0.5", {"threshold_strict": False}), ("denominator = state total", {"denominator": "total"}),
            ("unweighted mean of regions", {"country_weighting": "unweighted"}),
            ("E1 only (human_rating_alpha), not the measure", {"rating_column": "human_rating_alpha"})]
rows = []
for name, change in variants:
    s = dict(base, **change)
    cw = ex.link(det.itertuples(index=False, name=None), ex.soc_scores(occ, s["rating_column"]))
    by, c = ex.state_shares(oews, cw, s)
    rows.append((name, round(c, 2), by.share_high.idxmin(), round(by.share_high.min(), 2),
                 round(by.loc["Wyoming", "share_high"], 2), round(by.loc["District of Columbia", "share_high"], 2)))
t = pd.DataFrame(rows, columns=["variant", "US", "min region", "min", "Wyoming", "District of Columbia"])
t.to_csv(out / "diagnostics.tsv", sep="\t", index=False)
print(t.to_string(index=False))
