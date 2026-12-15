"""Pull New Mexico rows from the BLS OEWS state files and attach each job's AI group from the national file."""
import sys, glob, re, pandas as pd, numpy as np
src, out = sys.argv[1], sys.argv[2]
frames = []
for f in sorted(glob.glob(src + "/*state_M20*_dl.xlsx")):
    year = int(re.search(r"M(20\d\d)", f).group(1))
    s = pd.read_excel(f, sheet_name=0, dtype=str); s.columns = [c.upper() for c in s.columns]
    nm = s[(s.PRIM_STATE == "NM") & (s.O_GROUP == "detailed")].copy()
    nm["YEAR"] = year
    frames.append(nm)
nm = pd.concat(frames)
for c in ["TOT_EMP","A_PCT10","A_PCT25","A_MEDIAN","A_PCT75","A_PCT90","H_PCT10","H_PCT90"]:
    nm[c + "_RAW"] = nm[c]
    nm[c] = pd.to_numeric(nm[c].astype(str).str.replace(",", "").str.strip(), errors="coerce")
nm["P90_TOPCODED"] = nm.A_PCT90_RAW.astype(str).str.strip().eq("#") | nm.H_PCT90_RAW.astype(str).str.strip().eq("#")
nm["RATIO_90_10"] = np.where(nm.A_PCT10.notna() & nm.A_PCT90.notna(), nm.A_PCT90 / nm.A_PCT10, nm.H_PCT90 / nm.H_PCT10)
nm.loc[nm.P90_TOPCODED, "RATIO_90_10"] = np.nan
w = nm.pivot_table(index="OCC_CODE", columns="YEAR",
                   values=["TOT_EMP","A_PCT10","A_MEDIAN","A_PCT90","RATIO_90_10"], aggfunc="first")
w.columns = [f"NM_{v}_{y}" for v, y in w.columns]
w = w.reset_index()
nat = pd.read_csv(out + "/ai_wages_merged.csv")
keep = ["OCC_CODE","OCC_TITLE","AI_GROUP","AUTOMATION_SHARE","AI_USAGE_PCT","JOB_ZONE",
        "RATIO_90_10_2022","RATIO_90_10_2023","RATIO_90_10_2024","RATIO_90_10_2025"]
m = w.merge(nat[keep].rename(columns=lambda c: "US_" + c if c.startswith("RATIO") else c), on="OCC_CODE", how="left")
m.to_csv(out + "/ai_wages_new_mexico.csv", index=False)
both = m.NM_RATIO_90_10_2022.notna() & m.NM_RATIO_90_10_2023.notna()
print("NM jobs per year:", nm.groupby("YEAR").size().to_dict())
print("NM jobs with pay gap in both years:", int(both.sum()), "| with an AI group:", int((both & m.AI_GROUP.notna()).sum()))
print(m[both].AI_GROUP.value_counts(dropna=False).to_dict())
print("NM 2022 total workers in detailed jobs (thousands):", round(nm[nm.YEAR==2022].TOT_EMP.sum()/1e3,1))
