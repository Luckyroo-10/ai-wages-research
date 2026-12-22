"""Two more robustness checks of the main comparison (2022 to 2025):
  1. Halves instead of thirds: split the AI-using jobs at the middle (median) automation share.
  2. Weighting by workers: jobs with more workers count more (weights = number of workers in May 2022).

Run after script 5:
    python3 9_more_robustness.py ../data ../results

Reads data/ai_wages_merged.csv. Writes results/more_robustness.txt.
Same jobs and same pay gap change as script 5: 100 x change in ln(90th / 10th percentile wage).
"""
import sys, os
import numpy as np, pandas as pd
from scipy import stats

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
order = ["automation-heavy (coworker)", "middle", "assistance-heavy (copilot)", "little or no AI use"]
m = pd.read_csv(os.path.join(src, "ai_wages_merged.csv"))
d = m[m.AI_GROUP.isin(order)].copy()
x = d[d.RATIO_90_10_2022.notna() & d.RATIO_90_10_2025.notna()].copy()
x["d"] = 100 * (np.log(x.RATIO_90_10_2025) - np.log(x.RATIO_90_10_2022))

lines = []
def say(text=""):
    print(text)
    lines.append(text)

def wls(y, X, w):
    """Weighted least squares with robust (HC1) standard errors."""
    sw = np.sqrt(w)
    Xw, yw = X * sw[:, None], y * sw
    b = np.linalg.lstsq(Xw, yw, rcond=None)[0]
    e = yw - Xw @ b
    n, k = X.shape
    XtXi = np.linalg.inv(Xw.T @ Xw)
    V = XtXi @ (Xw.T * e ** 2) @ Xw @ XtXi * n / (n - k)
    se = np.sqrt(np.diag(V))
    return b, se, 2 * stats.t.sf(np.abs(b / se), n - k)

# 1. Halves: the median is taken over the same AI-using jobs that define the thirds in script 2
ai_jobs = d[d.AI_GROUP.isin(order[:3])]
med = ai_jobs.AUTOMATION_SHARE.median()
h = x[x.AI_GROUP.isin(order[:3])].copy()
h["HALF"] = np.where(h.AUTOMATION_SHARE > med, "more automation", "more assistance")
say("1. HALVES INSTEAD OF THIRDS")
say(f"AI-using jobs split at the median automation share ({med:.3f}), over the {len(ai_jobs)} AI-using jobs")
for g in ["more automation", "more assistance"]:
    v = h[h.HALF == g].d
    say(f"  {g} half: {len(v)} jobs, mean change in pay gap {v.mean():.2f}%")
a, s = h[h.HALF == "more automation"].d, h[h.HALF == "more assistance"].d
say(f"  More-automation half minus more-assistance half = {a.mean() - s.mean():.2f} percentage points, "
    f"Welch p = {stats.ttest_ind(a, s, equal_var=False)[1]:.3f}")

# 2. Weighting by number of workers in May 2022
w = x[x.TOT_EMP_2022.notna()].copy()
say()
say("2. WEIGHTED BY NUMBER OF WORKERS (May 2022 employment)")
for g in order:
    v = w[w.AI_GROUP == g]
    say(f"  {g}: {len(v)} jobs, {v.TOT_EMP_2022.sum() / 1e6:.1f} million workers, "
        f"weighted mean change {np.average(v.d, weights=v.TOT_EMP_2022):.2f}% (unweighted {v.d.mean():.2f}%)")
s2 = w[w.AI_GROUP.isin([order[0], order[2]])]
X = np.column_stack([np.ones(len(s2)), (s2.AI_GROUP == order[0]).astype(float)])
b, se, p = wls(s2.d.values, X, s2.TOT_EMP_2022.values.astype(float))
say(f"  Coworker minus copilot, weighted by workers: {b[1]:.2f} percentage points (robust SE {se[1]:.2f}), p = {p[1]:.3f}, n = {len(s2)}")

with open(os.path.join(out, "more_robustness.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nWrote more_robustness.txt to", out)
