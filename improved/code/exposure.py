"""Share of employment in occupations highly exposed to generative AI, by US state (OECD 2024, Figure 3.10).

Each choice the report leaves open is a switch in settings.json; out/choices.tsv says where each comes from."""
import zipfile
import pandas as pd

SOC_LEN = 7  # "13-1021"


def soc_scores(occ, col):
    """O*NET-SOC 2019 code -> 6-digit SOC score: the .00 row when present, else the mean of the sub-codes."""
    occ = occ[["O*NET-SOC Code", col]].dropna().copy()
    occ["soc"] = occ["O*NET-SOC Code"].str[:SOC_LEN]
    occ["is00"] = occ["O*NET-SOC Code"].str.endswith(".00")
    out = {}
    for soc, g in occ.groupby("soc"):
        base = g[g.is00]
        out[soc] = float(base[col].iloc[0]) if len(base) else float(g[col].mean())
    return pd.Series(out, name="score")


def link(codes_titles, soc):
    """OEWS detailed code -> (score, rule). Rules as in log/frozen.txt C3."""
    rows = []
    for code, title in codes_titles:
        if code in soc.index:
            rows.append((code, soc[code], "direct"))
            continue
        if title.strip().endswith("All Other"):
            rows.append((code, None, "all other: dropped"))
            continue
        if code.endswith("0"):
            kids = soc[soc.index.str.startswith(code[:-1])]
            if len(kids):
                rows.append((code, float(kids.mean()), "aggregate ending in 0"))
                continue
        kids = soc[soc.index.str.startswith(code[:6])]
        if len(kids):
            rows.append((code, float(kids.mean()), "broad group stand-in"))
        else:
            rows.append((code, None, "no score"))
    return pd.DataFrame(rows, columns=["OCC_CODE", "score", "rule"])


def read_oews(zip_path, member):
    with zipfile.ZipFile(zip_path) as z:
        return pd.read_excel(z.open(member), dtype=str)


def state_shares(oews, crosswalk, s):
    """Return per-state table and the country value."""
    groups = set(oews["O_GROUP"].unique())
    if not groups <= {"detailed", "major", "total", "broad", "minor"}:
        raise SystemExit(f"unexpected O_GROUP values: {groups}")
    tot = oews[oews.O_GROUP == "total"][["AREA_TITLE", "TOT_EMP"]].copy()
    tot["state_total"] = pd.to_numeric(tot.TOT_EMP, errors="coerce")
    d = oews[(oews.O_GROUP == "detailed") & (~oews.AREA_TITLE.isin(s["drop_areas"]))].copy()
    d["emp"] = pd.to_numeric(d.TOT_EMP, errors="coerce")  # "**" -> NaN, dropped
    d = d.merge(crosswalk[["OCC_CODE", "score"]], on="OCC_CODE", how="left", validate="many_to_one")
    thr = s["threshold"]
    d["high"] = (d.score > thr) if s["threshold_strict"] else (d.score >= thr)
    cov = d[d.emp.notna() & d.score.notna()]
    if cov.empty:
        raise ValueError("no employment matched a score: check the merge key")
    by = cov.groupby("AREA_TITLE").apply(
        lambda g: pd.Series({"emp_covered": g.emp.sum(), "emp_high": g.loc[g.high, "emp"].sum()}), include_groups=False)
    by = by.join(tot.set_index("AREA_TITLE")["state_total"])
    by["emp_detailed_published"] = d[d.emp.notna()].groupby("AREA_TITLE").emp.sum()
    denom = by.emp_covered if s["denominator"] == "covered" else by.state_total
    by["share_high"] = 100 * by.emp_high / denom
    if s["country_weighting"] == "employment":
        country = 100 * by.emp_high.sum() / denom.sum()
    else:
        country = by.share_high.mean()
    return by, country
