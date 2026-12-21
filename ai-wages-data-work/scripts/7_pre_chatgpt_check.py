"""Pre-ChatGPT check: were coworker and copilot jobs already moving apart before ChatGPT came out (November 2022)?

Run after script 5:
    python3 7_pre_chatgpt_check.py ../data ../results

Reads data/ai_wages_merged.csv. Writes results/pre_chatgpt_check.txt.

Before ChatGPT: May 2019 to May 2022 (3 years). After ChatGPT: May 2022 to May 2025 (3 years).
Pay gap = 90th / 10th percentile wage, change = 100 x (ln(later gap) - ln(earlier gap)), about a percent change.
Each job counts once. Jobs without a published pay gap in a year ("#" or "*" in BLS) are left out for that comparison.
May 2020 is skipped in the year-by-year table because of COVID.
"""
import sys, os
import numpy as np, pandas as pd
from scipy import stats

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
order = ["automation-heavy (coworker)", "middle", "assistance-heavy (copilot)", "little or no AI use"]
m = pd.read_csv(os.path.join(src, "ai_wages_merged.csv"))
d = m[m.AI_GROUP.isin(order)].copy()

lines = []
def say(text=""):
    print(text)
    lines.append(text)

def change(x, a, b):
    return 100 * (np.log(x[f"RATIO_90_10_{b}"]) - np.log(x[f"RATIO_90_10_{a}"]))

def compare(x, col, label):
    cw, cp = x[x.AI_GROUP == order[0]][col].dropna(), x[x.AI_GROUP == order[2]][col].dropna()
    t, p = stats.ttest_ind(cw, cp, equal_var=False)
    say(f"  {label}: coworker minus copilot = {cw.mean() - cp.mean():.2f} percentage points "
        f"(coworker n = {len(cw)}, copilot n = {len(cp)}), Welch p = {p:.3f}")

# 1. Before ChatGPT, every job with a pay gap in 2019 and 2022
pre = d[d.RATIO_90_10_2019.notna() & d.RATIO_90_10_2022.notna()].copy()
pre["d_pre"] = change(pre, 2019, 2022)
say("1. BEFORE CHATGPT: change in pay gap, May 2019 to May 2022")
say(f"Jobs with a pay gap in both years: {len(pre)} of {len(d)}")
for g in order:
    v = pre[pre.AI_GROUP == g].d_pre
    say(f"  {g}: {len(v)} jobs, mean change {v.mean():.2f}%")
compare(pre, "d_pre", "2019 to 2022")

# 2. The same jobs before and after ChatGPT
same = d[d.RATIO_90_10_2019.notna() & d.RATIO_90_10_2022.notna() & d.RATIO_90_10_2025.notna()].copy()
same["d_pre"] = change(same, 2019, 2022)
same["d_post"] = change(same, 2022, 2025)
same["d_diff"] = same.d_post - same.d_pre
say()
say("2. SAME JOBS BEFORE AND AFTER CHATGPT (pay gap published in 2019, 2022 and 2025)")
say(f"Jobs: {len(same)}")
for g in order:
    v = same[same.AI_GROUP == g]
    say(f"  {g}: {len(v)} jobs, before {v.d_pre.mean():.2f}%, after {v.d_post.mean():.2f}%")
compare(same, "d_pre", "Before (2019 to 2022)")
compare(same, "d_post", "After (2022 to 2025)")
compare(same, "d_diff", "Change from before to after (after minus before)")

# 3. Year by year, same jobs in every year: average log pay gap relative to 2022
years = [2019, 2021, 2022, 2023, 2024, 2025]
yy = d[np.all([d[f"RATIO_90_10_{y}"].notna() for y in years], axis=0)].copy()
say()
say("3. YEAR BY YEAR: average pay gap compared with 2022 (percent), same jobs in every year")
say(f"Jobs with a pay gap in every one of {', '.join(map(str, years))}: {len(yy)}")
rows = {}
for g in order:
    v = yy[yy.AI_GROUP == g]
    rows[f"{g} (n = {len(v)})"] = {y: round(100 * (np.log(v[f'RATIO_90_10_{y}']) - np.log(v.RATIO_90_10_2022)).mean(), 2) for y in years}
say(pd.DataFrame(rows).T.to_string())

with open(os.path.join(out, "pre_chatgpt_check.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nWrote pre_chatgpt_check.txt to", out)
