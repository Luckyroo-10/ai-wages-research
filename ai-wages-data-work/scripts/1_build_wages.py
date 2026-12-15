"""Combine BLS OEWS national files (May 2019-2024) into one clean table of detailed occupations."""
import sys, glob, re, pandas as pd, numpy as np

src, out = sys.argv[1], sys.argv[2]
keep = ["OCC_CODE","OCC_TITLE","TOT_EMP","A_PCT10","A_PCT25","A_MEDIAN","A_PCT75","A_PCT90",
        "H_PCT10","H_PCT25","H_MEDIAN","H_PCT75","H_PCT90","ANNUAL","HOURLY"]
frames = []
for f in sorted(glob.glob(src + "/*national_M20*_dl.xlsx")):
    year = int(re.search(r"M(20\d\d)", f).group(1))
    df = pd.read_excel(f, sheet_name=0, dtype=str)
    df.columns = [c.upper() for c in df.columns]
    df = df[df["O_GROUP"] == "detailed"][keep].copy()
    df.insert(0, "YEAR", year)
    frames.append(df)
p = pd.concat(frames, ignore_index=True)

# Flags BLS uses: '#' = wage at or above the top-code; '*' / '**' = not available
for c in ["A_PCT90","H_PCT90"]:
    p[c + "_TOPCODED"] = p[c].astype(str).str.strip().eq("#")
num = [c for c in keep if c.startswith(("A_","H_"))] + ["TOT_EMP"]
for c in num:
    p[c] = pd.to_numeric(p[c].astype(str).str.replace(",", "").str.strip(), errors="coerce")
p["ANNUAL_ONLY"] = p["ANNUAL"].astype(str).str.upper().eq("TRUE")
p["HOURLY_ONLY"] = p["HOURLY"].astype(str).str.upper().eq("TRUE")
p = p.drop(columns=["ANNUAL","HOURLY"])

# 90/10 ratio: use annual wages; fall back to hourly for occupations BLS reports only hourly
p["RATIO_90_10"] = np.where(p["A_PCT10"].notna() & p["A_PCT90"].notna(),
                            p["A_PCT90"] / p["A_PCT10"], p["H_PCT90"] / p["H_PCT10"])
p["P90_TOPCODED"] = p["A_PCT90_TOPCODED"] | p["H_PCT90_TOPCODED"]
p.loc[p["P90_TOPCODED"], "RATIO_90_10"] = np.nan
p = p.drop(columns=["A_PCT90_TOPCODED","H_PCT90_TOPCODED"])
p.to_csv(out + "/oews_national_long.csv", index=False)

# Wide table: one row per occupation, the years the analysis compares
w = p.pivot_table(index="OCC_CODE", columns="YEAR",
                  values=["TOT_EMP","A_PCT10","A_MEDIAN","A_PCT90","RATIO_90_10"], aggfunc="first")
w.columns = [f"{v}_{y}" for v, y in w.columns]
titles = p.sort_values("YEAR").groupby("OCC_CODE")["OCC_TITLE"].last()
w.insert(0, "OCC_TITLE", titles)
w["TOPCODED_ANY_YEAR"] = p.groupby("OCC_CODE")["P90_TOPCODED"].any()
w["IN_ALL_YEARS"] = p.groupby("OCC_CODE")["YEAR"].nunique().eq(p["YEAR"].nunique())
w = w.reset_index()
w.to_csv(out + "/oews_national_wide.csv", index=False)

# Report
print("rows per year:", p.groupby("YEAR").size().to_dict())
print("occupations total:", w.shape[0], "| in all 6 years:", int(w["IN_ALL_YEARS"].sum()))
s19, s22, s24 = (set(p[p.YEAR==y].OCC_CODE) for y in (2019, 2022, 2024))
print("in both 2022 & 2024:", len(s22 & s24), "| 2019&2022&2024:", len(s19 & s22 & s24))
print("2019 codes not in 2022:", len(s19 - s22), "| 2022 codes not in 2019:", len(s22 - s19))
print("top-coded 90th pct by year:", p.groupby("YEAR")["P90_TOPCODED"].sum().to_dict())
print("missing ratio by year:", p.groupby("YEAR")["RATIO_90_10"].apply(lambda s: int(s.isna().sum())).to_dict())
tot = p.groupby("YEAR")["TOT_EMP"].sum()
print("employment covered (millions):", (tot/1e6).round(1).to_dict())
