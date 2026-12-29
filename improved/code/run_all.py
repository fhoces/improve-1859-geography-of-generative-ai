"""One command: python3 code/run_all.py <inputs folder> [<out folder>]"""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import exposure as ex

def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: run_all.py <inputs folder> [<out folder>]")
    inp = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent / "out"
    out.mkdir(parents=True, exist_ok=True)
    s = json.loads((Path(__file__).resolve().parent / "settings.json").read_text())
    occ_p, oews_p = inp / "eloundou" / "occ_level.csv", inp / "oews" / "oesm23st.zip"
    for p in (occ_p, oews_p):
        if not p.exists():
            raise SystemExit(f"missing input: {p}")
    occ = pd.read_csv(occ_p)
    soc = ex.soc_scores(occ, s["rating_column"])
    oews = ex.read_oews(oews_p, s["oews_zip_member"])
    det = oews[oews.O_GROUP == "detailed"][["OCC_CODE", "OCC_TITLE"]].drop_duplicates("OCC_CODE")
    cw = ex.link(det.itertuples(index=False, name=None), soc)
    cw.to_csv(out / "crosswalk.tsv", sep="\t", index=False)
    by, country = ex.state_shares(oews, cw, s)
    by.round(3).to_csv(out / "states.tsv", sep="\t")
    cov = by.emp_covered.sum() / by.emp_detailed_published.sum()
    lines = [f"settings: {json.dumps(s)}",
             f"OEWS detailed codes: {len(cw)}; scored: {cw.score.notna().sum()}; rules: {cw.rule.value_counts().to_dict()}",
             f"regions: {len(by)}; employment covered by a score: {100*cov:.2f} percent of published detailed employment",
             f"US share highly exposed now or near future: {country:.2f}",
             f"minimum region: {by.share_high.idxmin()} {by.share_high.min():.2f}",
             f"maximum region: {by.share_high.idxmax()} {by.share_high.max():.2f}"]
    (out / "result.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return by, country

if __name__ == "__main__":
    main()
