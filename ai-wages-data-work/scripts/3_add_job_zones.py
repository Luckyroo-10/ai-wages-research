"""Add O*NET Job Zones (1-5: how much preparation a job needs) to the merged AI-wages file."""
import sys, pandas as pd, numpy as np
jzf, out = sys.argv[1], sys.argv[2]
jz = pd.read_excel(jzf)
jz["OCC_CODE"] = jz["O*NET-SOC Code"].str[:7]
# One value per BLS code: use the main O*NET code (.00) when it exists, otherwise average the sub-codes
main = jz[jz["O*NET-SOC Code"].str.endswith(".00")].groupby("OCC_CODE")["Job Zone"].mean()
avg = jz.groupby("OCC_CODE")["Job Zone"].mean()
zone = avg.copy(); zone.update(main)
f = pd.read_csv(out + "/ai_wages_merged.csv").drop(columns=["JOB_ZONE"], errors="ignore")
def lookup(code):
    if code in zone.index: return zone[code]
    if code.endswith("0"):                       # combined BLS codes: average the codes they cover
        s = zone[zone.index.str.startswith(code[:6])]
        return s.mean() if len(s) else np.nan
    return np.nan
f["JOB_ZONE"] = f.OCC_CODE.map(lookup).round(1)
f.to_csv(out + "/ai_wages_merged.csv", index=False)
cur = f[f.AI_GROUP != "not in both 2022 and 2024"]
print("Job Zone counts in file:", jz["Job Zone"].value_counts().sort_index().to_dict())
print("2022/24 jobs with a Job Zone:", int(cur.JOB_ZONE.notna().sum()), "of", len(cur))
print("missing:", cur[cur.JOB_ZONE.isna()][["OCC_CODE","OCC_TITLE"]].values.tolist())
print(cur.groupby("AI_GROUP").JOB_ZONE.agg(["mean","count"]).round(2).to_string())
