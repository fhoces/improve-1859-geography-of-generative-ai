"""Checks and planted errors. python3 test/test_build.py <inputs folder> <out folder>
Writes <out>/checks.txt. Targets read off Figure 3.10 of the report live here only, never in code/."""
import json, sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
import exposure as ex

TARGET_US, TARGET_WY, TARGET_DC = 43, 33.8, 68.9  # Figure 3.10, read off the figure (see log/frozen.txt)

def match(ours, target, digits_target):
    return abs(ours - target) <= 0.04 * abs(target) and round(ours) == digits_target

inp, out = Path(sys.argv[1]), Path(sys.argv[2])
s = json.loads((ROOT / "code" / "settings.json").read_text())
occ = pd.read_csv(inp / "eloundou" / "occ_level.csv")
oews = ex.read_oews(inp / "oews" / "oesm23st.zip", s["oews_zip_member"])
det = oews[oews.O_GROUP == "detailed"][["OCC_CODE", "OCC_TITLE"]].drop_duplicates("OCC_CODE")
cw = ex.link(det.itertuples(index=False, name=None), ex.soc_scores(occ, s["rating_column"]))
by, us = ex.state_shares(oews, cw, s)
lines = []
def check(name, ok, pair):
    lines.append(f"{'PASSED' if ok else 'FAILED'}\t{name}\t{pair}")
    return ok

# Integrity checks on the real inputs
check("51 regions (50 states and DC)", len(by) == 51, f"{len(by)} vs 51")
cov = by.emp_covered.sum() / by.emp_detailed_published.sum()
check("employment with a score >= 95 percent", cov >= 0.95, f"{100*cov:.2f}")
def direct_share(oews_df, cw_df):
    """Share of published detailed employment (50 states and DC) linked by a direct code match."""
    d = oews_df[(oews_df.O_GROUP == "detailed") & (~oews_df.AREA_TITLE.isin(s["drop_areas"]))].copy()
    d["emp"] = pd.to_numeric(d.TOT_EMP, errors="coerce")
    d = d[d.emp.notna()].merge(cw_df[["OCC_CODE", "rule"]], on="OCC_CODE", how="left")
    return d.loc[d.rule == "direct", "emp"].sum() / d.emp.sum()
dsh = direct_share(oews, cw)
check("employment linked by a direct code match >= 90 percent", dsh >= 0.90, f"{100*dsh:.2f}")
check("detailed employment <= state total, every region", bool((by.emp_detailed_published <= by.state_total).all()), "all regions")
# Targets (read off Figure 3.10)
check("MAIN: US share highly exposed, now or near future", match(us, TARGET_US, 43), f"ours {us:.2f} vs about {TARGET_US}")
wy, dc = by.loc["Wyoming", "share_high"], by.loc["District of Columbia", "share_high"]
check("side: Wyoming", match(wy, TARGET_WY, 34), f"ours {wy:.2f} vs about {TARGET_WY}")
check("side: District of Columbia", match(dc, TARGET_DC, 69), f"ours {dc:.2f} vs about {TARGET_DC}")
check("side: region with the lowest share is Wyoming", by.share_high.idxmin() == "Wyoming", f"ours {by.share_high.idxmin()} vs Wyoming")

# Planted errors: each must be caught (the inner check must fail)
# T1 wrong column (E1 only)
cw1 = ex.link(det.itertuples(index=False, name=None), ex.soc_scores(occ, "human_rating_alpha"))
_, us1 = ex.state_shares(oews, cw1, s)
check("planted T1 (alpha column) caught by the main match", not match(us1, TARGET_US, 43), f"planted gives {us1:.2f}")
# T2 wrong aggregation, on a made-up two-region file in the OEWS layout
cols = list(oews.columns)
def row(area, grp, code, title, emp):
    r = dict.fromkeys(cols, ""); r.update(AREA_TITLE=area, O_GROUP=grp, OCC_CODE=code, OCC_TITLE=title, TOT_EMP=emp); return r
fake = pd.DataFrame([row("Big", "total", "00-0000", "All Occupations", "1000"), row("Big", "detailed", "A", "a", "900"),
                     row("Big", "detailed", "B", "b", "100"), row("Small", "total", "00-0000", "All Occupations", "100"),
                     row("Small", "detailed", "A", "a", "10"), row("Small", "detailed", "B", "b", "90")])
fcw = pd.DataFrame({"OCC_CODE": ["A", "B"], "score": [0.9, 0.1]})
_, pooled = ex.state_shares(fake, fcw, s)
_, unweighted = ex.state_shares(fake, fcw, dict(s, country_weighting="unweighted"))
check("made-up file: pooled share is 910/1100", abs(pooled - 100 * 910 / 1100) < 1e-9, f"{pooled:.3f} vs {100*910/1100:.3f}")
check("planted T2 (unweighted mean) caught", abs(unweighted - 100 * 910 / 1100) > 1, f"planted gives {unweighted:.3f}")
# T3 wrong filter: major groups counted with detailed
bad = oews.copy(); bad.loc[bad.O_GROUP == "major", "O_GROUP"] = "detailed"
cw3 = ex.link(bad[bad.O_GROUP == "detailed"][["OCC_CODE", "OCC_TITLE"]].drop_duplicates("OCC_CODE").itertuples(index=False, name=None),
              ex.soc_scores(occ, s["rating_column"]))
by3, _ = ex.state_shares(bad, cw3, s)
check("planted T3 (major rows kept) caught by the employment-total check",
      not bool((by3.emp_detailed_published <= by3.state_total).all()), "detailed sum exceeds total")
# T4 wrong merge key: 8-digit O*NET codes against 6-digit OEWS codes
soc8 = occ.set_index("O*NET-SOC Code")[s["rating_column"]]
cw4 = ex.link(det.itertuples(index=False, name=None), soc8)
# Second check (2026-12-28): the earlier version blanked every non-direct link before testing, so the planted error was
# caught by construction. With the real link, the fallback rules rescue an 8-digit key (coverage 96.37), so the check
# that must catch it is the share of employment linked directly.
d4 = direct_share(oews, cw4)
check("planted T4 (8-digit key) caught by the direct-link check", d4 < 0.90, f"direct link {100*d4:.2f}")

(out / "checks.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
