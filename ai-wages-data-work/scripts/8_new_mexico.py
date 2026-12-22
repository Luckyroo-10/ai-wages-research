"""New Mexico comparison: does the coworker vs copilot pattern show up in New Mexico's pay data?

Run after scripts 4 and 5:
    python3 8_new_mexico.py ../data ../results

Reads data/ai_wages_new_mexico.csv (made by script 4 from the BLS state files). Writes results/new_mexico.txt.

Jobs keep their national AI group (AI use is measured by job, not by state).
Pay gap = 90th / 10th percentile wage in New Mexico; change = 100 x (ln(later gap) - ln(earlier gap)).
Each job counts once. Jobs without a published New Mexico pay gap ("#" or "*" in BLS) are left out.
State estimates come from smaller samples than national ones, so they are noisier.
"""
import sys, os
import numpy as np, pandas as pd
from scipy import stats

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
order = ["automation-heavy (coworker)", "middle", "assistance-heavy (copilot)", "little or no AI use"]
nm = pd.read_csv(os.path.join(src, "ai_wages_new_mexico.csv"))
nm = nm[nm.AI_GROUP.isin(order)].copy()

lines = []
def say(text=""):
    print(text)
    lines.append(text)

def compare(x, col, label):
    cw, cp = x[x.AI_GROUP == order[0]][col].dropna(), x[x.AI_GROUP == order[2]][col].dropna()
    p = stats.ttest_ind(cw, cp, equal_var=False)[1]
    say(f"  {label}: coworker minus copilot = {cw.mean() - cp.mean():.2f} percentage points "
        f"(coworker n = {len(cw)}, copilot n = {len(cp)}), Welch p = {p:.3f}")

say(f"Jobs in the four AI groups found in the New Mexico files: {len(nm)}")
for a, b in [(2022, 2025), (2022, 2024)]:
    x = nm[nm[f"NM_RATIO_90_10_{a}"].notna() & nm[f"NM_RATIO_90_10_{b}"].notna()].copy()
    x["d_nm"] = 100 * (np.log(x[f"NM_RATIO_90_10_{b}"]) - np.log(x[f"NM_RATIO_90_10_{a}"]))
    x["d_us"] = 100 * (np.log(x[f"US_RATIO_90_10_{b}"]) - np.log(x[f"US_RATIO_90_10_{a}"]))
    say()
    say(f"NEW MEXICO, {a} TO {b}: {len(x)} jobs with a New Mexico pay gap in both years")
    for g in order:
        v = x[x.AI_GROUP == g]
        say(f"  {g}: {len(v)} jobs, mean change {v.d_nm.mean():.2f}%")
    compare(x, "d_nm", "New Mexico")
    both = x[x.d_us.notna()]
    say(f"  Same {len(both)} jobs, national pay gaps instead (for comparison):")
    compare(both, "d_us", "National")

with open(os.path.join(out, "new_mexico.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nWrote new_mexico.txt to", out)
