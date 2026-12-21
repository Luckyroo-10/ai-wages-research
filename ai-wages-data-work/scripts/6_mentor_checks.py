"""Mentor's two checks: does the coworker vs copilot result hold (1) within skill tiers and (2) within industries?

Run after script 5:
    python3 6_mentor_checks.py ../inputs ../data ../results

Raw files it reads from the inputs folder (all from BLS, real published data):
    occupation.xlsx            BLS Employment Projections, Table 1.2 (typical education needed for entry)
                               https://www.bls.gov/emp/tables/occupational-projections-and-characteristics.htm
    natsector_M2022_dl.xlsx    OEWS national by industry, 20 sectors, May 2022 (inside oesm22in4.zip)
    natsector_M2025_dl.xlsx    same, May 2025 (inside oesm25in4.zip)
    nat3d_M2022_dl.xlsx        OEWS national by industry, 85 three-digit industries, May 2022
    nat3d_M2025_dl.xlsx        same, May 2025

It saves what it builds from them in the data folder, so the checks can be rerun from the data folder alone:
    job_skill_tiers.csv                    each job's typical entry education and skill tier
    industry_pay_gap_changes_2022_2025.csv each job-by-industry cell's 90/10 pay gap in 2022 and 2025

If the raw files are not in the inputs folder, the script uses those two saved files instead.
Results go to results/mentor_checks.txt.

Skill tiers (mentor's definition):
    Low skill:    no formal educational credential, or a high school diploma
    Middle skill: some college, a postsecondary nondegree award, or an associate's degree
    High skill:   bachelor's degree or higher
Nothing is estimated: jobs or cells without published wages ("#" or "*" in BLS) are left out.
"""
import sys, os
import numpy as np, pandas as pd
from scipy import stats

inp, data, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
order = ["automation-heavy (coworker)", "middle", "assistance-heavy (copilot)", "little or no AI use"]
tiers = ["Low skill", "Middle skill", "High skill"]
tier_map = {"No formal educational credential": "Low skill", "High school diploma or equivalent": "Low skill",
            "Some college, no degree": "Middle skill", "Postsecondary nondegree award": "Middle skill",
            "Associate's degree": "Middle skill", "Bachelor's degree": "High skill",
            "Master's degree": "High skill", "Doctoral or professional degree": "High skill"}
num = lambda s: pd.to_numeric(s, errors="coerce")

# ---------- Build (or load) the skill tiers ----------
tier_file = os.path.join(data, "job_skill_tiers.csv")
ep = os.path.join(inp, "occupation.xlsx")
if os.path.exists(ep):
    raw = pd.read_excel(ep, sheet_name="Table 1.2", header=None, dtype=str)
    hdr = raw.index[raw.apply(lambda r: r.astype(str).str.contains("Typical education", case=False).any(), axis=1)][0]
    t = raw.iloc[hdr + 1:].copy()
    t.columns = [str(c).strip() for c in raw.iloc[hdr]]
    code_col = [c for c in t.columns if "code" in c.lower()][0]
    title_col = [c for c in t.columns if "title" in c.lower()][0]
    edu_col = [c for c in t.columns if "typical education" in c.lower()][0]
    t = t[t[code_col].astype(str).str.match(r"^\d\d-\d{4}$", na=False)]
    t = t.rename(columns={code_col: "OCC_CODE", title_col: "EP_TITLE", edu_col: "EDUCATION"})
    t = t[["OCC_CODE", "EP_TITLE", "EDUCATION"]].drop_duplicates("OCC_CODE")
    t["TIER"] = t.EDUCATION.map(tier_map)
    t.to_csv(tier_file, index=False)
tiers_df = pd.read_csv(tier_file)

# ---------- Build (or load) the job-by-industry pay gap changes ----------
ind_file = os.path.join(data, "industry_pay_gap_changes_2022_2025.csv")

def load_ind(path):
    x = pd.read_excel(path, dtype=str)
    x.columns = [c.upper() for c in x.columns]
    x = x[x.O_GROUP == "detailed"].copy()
    a = num(x.A_PCT90) / num(x.A_PCT10)
    h = num(x.H_PCT90) / num(x.H_PCT10)
    x["RATIO"] = a.where(a.notna(), h)  # annual wages, or hourly where BLS gives hourly only
    return x[["NAICS", "NAICS_TITLE", "OCC_CODE", "RATIO"]]

if all(os.path.exists(os.path.join(inp, f"{lvl}_M{y}_dl.xlsx")) for lvl in ("natsector", "nat3d") for y in (2022, 2025)):
    parts = []
    for lvl, label in (("natsector", "sector"), ("nat3d", "3-digit industry")):
        a = load_ind(os.path.join(inp, f"{lvl}_M2022_dl.xlsx"))
        b = load_ind(os.path.join(inp, f"{lvl}_M2025_dl.xlsx"))
        mrg = a.merge(b[["NAICS", "OCC_CODE", "RATIO"]], on=["NAICS", "OCC_CODE"], suffixes=("_2022", "_2025"))
        mrg.insert(0, "LEVEL", label)
        parts.append(mrg)
    pd.concat(parts).to_csv(ind_file, index=False)
ind = pd.read_csv(ind_file, dtype={"NAICS": str})

# ---------- Main comparison data (same jobs and pay gaps as script 5) ----------
m = pd.read_csv(os.path.join(data, "ai_wages_merged.csv"))
d = m[m.AI_GROUP.isin(order)].merge(tiers_df[["OCC_CODE", "TIER"]], on="OCC_CODE", how="left")
x = d[d.RATIO_90_10_2022.notna() & d.RATIO_90_10_2025.notna()].copy()
x["d"] = 100 * (np.log(x.RATIO_90_10_2025) - np.log(x.RATIO_90_10_2022))

lines = []
def say(text=""):
    print(text)
    lines.append(text)


def ols(y, X, groups=None):
    """OLS coefficients with robust standard errors (HC1), or clustered by group when groups is given."""
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    n, k = X.shape
    XtXi = np.linalg.pinv(X.T @ X)
    if groups is None:
        meat = (X.T * e ** 2) @ X
        V = XtXi @ meat @ XtXi * n / (n - k)
        dof = n - k
    else:
        meat = np.zeros((k, k))
        for gid in np.unique(groups):
            s = X[groups == gid].T @ e[groups == gid]
            meat += np.outer(s, s)
        G = len(np.unique(groups))
        V = XtXi @ meat @ XtXi * (G / (G - 1)) * ((n - 1) / (n - k))
        dof = G - 1
    se = np.sqrt(np.diag(V))
    p = 2 * stats.t.sf(np.abs(b / se), dof)
    return b, se, p


# ---------- Check 1: skill tiers ----------
say("CHECK 1: SKILL TIERS (BLS typical education needed for entry)")
say(f"Jobs in the 2022-2025 comparison: {len(x)} | with a skill tier: {int(x.TIER.notna().sum())}")
say(f"Jobs in the four AI groups with no education level in Table 1.2: "
    f"{', '.join(d[d.TIER.isna()].OCC_TITLE) or 'none'}")
say()
say("Jobs per AI group and skill tier:")
say(pd.crosstab(x.AI_GROUP, x.TIER).reindex(index=order, columns=tiers).to_string())
say()
say("Mean change in pay gap (%) by AI group and skill tier:")
say(x.pivot_table(index="AI_GROUP", columns="TIER", values="d", aggfunc="mean")
    .reindex(index=order, columns=tiers).round(2).to_string())
say()
say("Coworker minus copilot within each skill tier (Welch t-test):")
for tr in tiers:
    s = x[x.TIER == tr]
    cw, cp = s[s.AI_GROUP == order[0]].d, s[s.AI_GROUP == order[2]].d
    say(f"  {tr}: {cw.mean() - cp.mean():.2f} percentage points (coworker n = {len(cw)}, copilot n = {len(cp)}), "
        f"p = {stats.ttest_ind(cw, cp, equal_var=False)[1]:.3f}")
s = x[x.AI_GROUP.isin([order[0], order[2]]) & x.TIER.notna()]
X = np.column_stack([np.ones(len(s)), (s.AI_GROUP == order[0]).astype(float)] +
                    [(s.TIER == tr).astype(float) for tr in tiers[1:]])
b, se, p = ols(s.d.values, X)
say(f"Coworker minus copilot, comparing only jobs in the same skill tier: {b[1]:.2f} percentage points "
    f"(robust SE {se[1]:.2f}), p = {p[1]:.3f}, n = {len(s)}")

# ---------- Check 2: industries ----------
say()
say("CHECK 2: INDUSTRIES (OEWS national by industry, each job's pay gap inside each industry)")
say("Each job-by-industry cell is one observation. Cells with a capped or missing wage in either year are left out.")
for label in ("sector", "3-digit industry"):
    c = ind[ind.LEVEL == label].merge(m[["OCC_CODE", "AI_GROUP"]], on="OCC_CODE")
    c = c[c.AI_GROUP.isin(order) & c.RATIO_2022.notna() & c.RATIO_2025.notna()].copy()
    c["d"] = 100 * (np.log(c.RATIO_2025) - np.log(c.RATIO_2022))
    say()
    say(f"By {label}: {c.NAICS.nunique()} industries, {len(c)} job-by-industry cells, {c.OCC_CODE.nunique()} jobs")
    for g in order:
        v = c[c.AI_GROUP == g]
        say(f"  {g}: {len(v)} cells, mean change in pay gap {v.d.mean():.2f}%")
    s = c[c.AI_GROUP.isin([order[0], order[2]])]
    inds = sorted(s.NAICS.unique())
    X = np.column_stack([(s.AI_GROUP == order[0]).astype(float)] + [(s.NAICS == k).astype(float) for k in inds])
    b, se, p = ols(s.d.values, X, groups=s.OCC_CODE.values)
    say(f"  Coworker minus copilot, comparing cells in the same industry: {b[0]:.2f} percentage points "
        f"(SE {se[0]:.2f}, clustered by job), p = {p[0]:.3f}, cells = {len(s)}, jobs = {s.OCC_CODE.nunique()}")
    # Same jobs as the main comparison, each counted once: national pay gap vs the job's average within-industry pay gap
    per_job = c.groupby("OCC_CODE").d.mean().rename("d_within").reset_index()
    j = x.merge(per_job, on="OCC_CODE")
    say("  Same jobs as the main comparison, each job counted once:")
    for col, name in (("d", "national pay gap (main measure)"), ("d_within", "average pay gap inside its industries")):
        cw, cp = j[j.AI_GROUP == order[0]][col], j[j.AI_GROUP == order[2]][col]
        say(f"    {name}: coworker minus copilot = {cw.mean() - cp.mean():.2f} percentage points "
            f"(coworker n = {len(cw)}, copilot n = {len(cp)}), p = {stats.ttest_ind(cw, cp, equal_var=False)[1]:.3f}")

with open(os.path.join(out, "mentor_checks.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nWrote mentor_checks.txt to", out, "and job_skill_tiers.csv, industry_pay_gap_changes_2022_2025.csv to", data)
