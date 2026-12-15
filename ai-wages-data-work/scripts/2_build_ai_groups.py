"""Occupation-level AI automation share from the Anthropic Economic Index (March 2025 release),
translated from 2010 SOC codes to the 2018 SOC codes BLS uses, then merged with OEWS wages."""
import sys, pandas as pd, numpy as np
d, out = sys.argv[1], sys.argv[2]
aa  = pd.read_csv(d + "/automation_vs_augmentation_by_task.csv")
pct = pd.read_csv(d + "/task_pct_v2.csv")
on  = pd.read_csv(d + "/onet_task_statements.csv")
cw  = pd.read_excel(d + "/soc_2010_to_2018_crosswalk.xlsx", header=8, dtype=str)
cw.columns = ["SOC2010","TITLE2010","SOC2018","TITLE2018"]
cw = cw.dropna(subset=["SOC2010","SOC2018"])
cw = cw[cw.SOC2010.str.match(r"^\d\d-\d{4}$") & cw.SOC2018.str.match(r"^\d\d-\d{4}$")]
w  = pd.read_csv(out + "/oews_national_wide.csv")
L  = pd.read_csv(out + "/oews_national_long.csv")

norm = lambda s: s.astype(str).str.strip().str.lower()
aa["key"], pct["key"], on["key"] = norm(aa.task_name), norm(pct.task_name), norm(on["Task"])
# Anthropic's definitions: automation = directive + feedback loop; augmentation = task iteration + validation + learning
aa["auto"] = aa.directive + aa.feedback_loop
aa["aug"]  = aa.task_iteration + aa.validation + aa.learning
t = pct[["key","pct"]].merge(aa[["key","auto","aug"]], on="key", how="left")

# Step 1: tasks -> 2010 occupations (a task listed under several occupations has its usage split equally)
links = on[["O*NET-SOC Code","key"]].drop_duplicates()
links["n_occ"] = links.groupby("key")["O*NET-SOC Code"].transform("nunique")
m = links.merge(t, on="key", how="inner")
m["use"] = m.pct / m.n_occ
m["use_auto"], m["use_aug"] = m.use * m.auto.fillna(0), m.use * m.aug.fillna(0)
m["SOC2010"] = m["O*NET-SOC Code"].str[:7]
o10 = m.groupby("SOC2010").agg(use=("use","sum"), use_auto=("use_auto","sum"),
                               use_aug=("use_aug","sum"), n_tasks=("key","nunique")).reset_index()

# Step 2: 2010 -> 2018 codes with the BLS crosswalk. When one old job split into several new ones,
# its AI use is divided in proportion to each new job's 2022 employment (equal split if unknown).
emp22 = L[L.YEAR == 2022].set_index("OCC_CODE").TOT_EMP
x = o10.merge(cw[["SOC2010","SOC2018"]], on="SOC2010", how="left")
unmapped10 = x[x.SOC2018.isna()]
x = x.dropna(subset=["SOC2018"])
x["emp"] = x.SOC2018.map(emp22)
g = x.groupby("SOC2010")
x["wt"] = np.where(g.emp.transform(lambda s: s.notna().all() and s.sum() > 0),
                   x.emp / g.emp.transform("sum"), 1 / g.SOC2018.transform("count"))
for c in ["use","use_auto","use_aug"]: x[c] = x[c] * x.wt
o18 = x.groupby("SOC2018").agg(use=("use","sum"), use_auto=("use_auto","sum"),
                               use_aug=("use_aug","sum"), n_tasks=("n_tasks","sum")).reset_index()

# Step 3: BLS sometimes publishes combined codes (e.g. 13-1020 "Buyers and Purchasing Agents").
# Codes ending in 0 cover every 2018 code that starts with the same 6 characters.
def lookup(code):
    if code in set(o18.SOC2018): return o18[o18.SOC2018 == code]
    if code.endswith("0"): return o18[o18.SOC2018.str.startswith(code[:6])]
    return o18.iloc[0:0]
rows = []
for code in w.OCC_CODE:
    s = lookup(code)
    rows.append(dict(OCC_CODE=code, AI_USAGE_PCT=s.use.sum(), USE_AUTO=s.use_auto.sum(),
                     USE_AUG=s.use_aug.sum(), N_AI_TASKS=int(s.n_tasks.sum()), HAS_AI_TASKS=len(s) > 0))
occ = pd.DataFrame(rows)
occ["CLASSIFIED_USE"] = occ.USE_AUTO + occ.USE_AUG
occ["AUTOMATION_SHARE"] = np.where(occ.CLASSIFIED_USE > 0, occ.USE_AUTO / occ.CLASSIFIED_USE, np.nan)
f = w.merge(occ, on="OCC_CODE", how="left")

# Groups among jobs BLS reports in both 2022 and 2024 with enough classified AI use
MIN_USE = 0.01   # at least 0.01% of all Claude conversations in the sample
in2224 = f.TOT_EMP_2022.notna() & f.TOT_EMP_2024.notna()
ok = in2224 & (f.CLASSIFIED_USE >= MIN_USE)
f["AI_GROUP"] = np.where(in2224, "little or no AI use", "not in both 2022 and 2024")
f.loc[ok, "AI_GROUP"] = pd.qcut(f.loc[ok, "AUTOMATION_SHARE"], 3,
    labels=["assistance-heavy (copilot)", "middle", "automation-heavy (coworker)"]).astype(str)
f = f.drop(columns=["USE_AUTO","USE_AUG"])
f.to_csv(out + "/ai_wages_merged.csv", index=False)

# ---- report ----
cur = f[in2224]
print("2010 AI occupations not in crosswalk:", len(unmapped10), unmapped10.SOC2010.tolist()[:15])
print("jobs in 2022&2024:", len(cur), "| matched:", int(cur.HAS_AI_TASKS.sum()), "| unmatched:", int((~cur.HAS_AI_TASKS).sum()))
print("unmatched:", cur[~cur.HAS_AI_TASKS][["OCC_CODE","OCC_TITLE"]].values.tolist())
tot18 = o18.use.sum()
print(f"AI use carried through crosswalk: {tot18:.1f}% | captured by 2022/24 BLS jobs: {cur.AI_USAGE_PCT.sum():.1f}%")
print(cur.AI_GROUP.value_counts().to_dict())
print("cutoffs:", cur.loc[ok,"AUTOMATION_SHARE"].quantile([0,1/3,2/3,1]).round(3).tolist())
print("2024 employment (M):", (cur.groupby("AI_GROUP").TOT_EMP_2024.sum()/1e6).round(1).to_dict())
show = ["OCC_CODE","OCC_TITLE","AUTOMATION_SHARE","AI_USAGE_PCT","N_AI_TASKS","AI_GROUP"]
print(cur[cur.OCC_CODE.isin(["15-1252","15-1253","15-1211","15-1232","13-2051","13-2098","43-4051","23-1011","27-3043","13-2011","13-1020","43-9061"])][show].round(3).to_string(index=False))
