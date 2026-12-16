"""Main comparison: did the pay gap (90th / 10th percentile wage) change differently across the four AI groups?

Run after scripts 1 to 4:
    python3 5_compare_groups.py ../output ../results

The first folder must hold ai_wages_merged.csv and oews_national_long.csv. The second folder gets:
    comparison_by_group.csv          average change in the pay gap per AI group, 2022-2025 and 2022-2024
    job_level_changes_2022_2025.csv  each job's change in pay gap and in entry-level, median and experienced pay
    tests.txt                        coworker vs copilot tests, the robustness checks, and the capped-wage check
    pay_gap_change_by_group.png      the figure

How the change is measured: 100 x (ln(pay gap in the later year) - ln(pay gap in the earlier year)),
which is about a percent change. Each job counts once (no weighting by number of workers).
Jobs with a capped 90th percentile wage ("#" in BLS) have no pay gap that year and are left out.
"""
import sys, os
import numpy as np, pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)

df = pd.read_csv(os.path.join(src, "ai_wages_merged.csv"))
order = ["automation-heavy (coworker)", "middle", "assistance-heavy (copilot)", "little or no AI use"]
d = df[df.AI_GROUP.isin(order)].copy()


def changes(d, a, b):
    """Change in log pay gap and log pay levels between year a and year b, for jobs with a pay gap in both years."""
    x = d[d[f"RATIO_90_10_{a}"].notna() & d[f"RATIO_90_10_{b}"].notna()].copy()
    x["d_gap"] = np.log(x[f"RATIO_90_10_{b}"]) - np.log(x[f"RATIO_90_10_{a}"])
    x["d_p10"] = np.log(x[f"A_PCT10_{b}"]) - np.log(x[f"A_PCT10_{a}"])
    x["d_p90"] = np.log(x[f"A_PCT90_{b}"]) - np.log(x[f"A_PCT90_{a}"])
    x["d_med"] = np.log(x[f"A_MEDIAN_{b}"]) - np.log(x[f"A_MEDIAN_{a}"])
    return x


def summarize(x, label):
    """Mean change per AI group with a 95% confidence interval (mean +/- 1.96 standard errors)."""
    rows = []
    for g in order:
        s = x[x.AI_GROUP == g]
        v = s.d_gap.dropna()
        se = v.std(ddof=1) / np.sqrt(len(v))
        rows.append(dict(period=label, group=g, jobs=len(v),
                         mean_change_gap_pct=100 * v.mean(),
                         ci_low=100 * (v.mean() - 1.96 * se), ci_high=100 * (v.mean() + 1.96 * se),
                         median_change_gap_pct=100 * v.median(),
                         mean_change_p10_pct=100 * s.d_p10.mean(),
                         mean_change_median_pct=100 * s.d_med.mean(),
                         mean_change_p90_pct=100 * s.d_p90.mean()))
    return pd.DataFrame(rows)


main = changes(d, 2022, 2025)
check = changes(d, 2022, 2024)
res = pd.concat([summarize(main, "2022-2025"), summarize(check, "2022-2024")])
res.to_csv(os.path.join(out, "comparison_by_group.csv"), index=False)
main[["OCC_CODE", "OCC_TITLE", "AI_GROUP", "AUTOMATION_SHARE", "JOB_ZONE", "RATIO_90_10_2022", "RATIO_90_10_2025",
      "d_gap", "d_p10", "d_med", "d_p90"]].to_csv(os.path.join(out, "job_level_changes_2022_2025.csv"), index=False)

lines = []
def say(text=""):
    print(text)
    lines.append(text)

say(f"Jobs in the four AI groups: {len(d)}")
say()
say("Average change in pay gap by AI group (percent, each job counted once):")
say(res.round(2).to_string(index=False))

# 1. Main test: coworker vs copilot, Welch t-test (does not assume equal spread in the two groups)
say()
for x, label in [(main, "2022-2025"), (check, "2022-2024")]:
    cw = x[x.AI_GROUP == order[0]].d_gap.dropna()
    cp = x[x.AI_GROUP == order[2]].d_gap.dropna()
    t, p = stats.ttest_ind(cw, cp, equal_var=False)
    say(f"{label}: coworker minus copilot = {100 * (cw.mean() - cp.mean()):.2f} percentage points, Welch t = {t:.2f}, p = {p:.3f}")

# 2. Robustness checks, 2022-2025
cw = main[main.AI_GROUP == order[0]].d_gap.dropna()
cp = main[main.AI_GROUP == order[2]].d_gap.dropna()
u, pu = stats.mannwhitneyu(cw, cp, alternative="two-sided")
say()
say("Robustness checks, 2022-2025:")
say(f"  Rank test (Mann-Whitney), coworker vs copilot: p = {pu:.3f}")
tm_cw, tm_cp = stats.trim_mean(cw, 0.1), stats.trim_mean(cp, 0.1)
say(f"  10% trimmed means: coworker {100 * tm_cw:.2f}, copilot {100 * tm_cp:.2f}, "
    f"difference {100 * (tm_cw - tm_cp):.2f} percentage points")

# Slope: change in pay gap on each AI-using job's exact automation share, with robust (HC1) standard errors
ai = main[main.AI_GROUP.isin(order[:3])].dropna(subset=["d_gap", "AUTOMATION_SHARE"])
X = np.column_stack([np.ones(len(ai)), ai.AUTOMATION_SHARE.values])
y = ai.d_gap.values
beta = np.linalg.lstsq(X, y, rcond=None)[0]
e = y - X @ beta
n, k = X.shape
XtXi = np.linalg.inv(X.T @ X)
V = XtXi @ (X.T * e ** 2) @ X @ XtXi * n / (n - k)
se = np.sqrt(np.diag(V))
p_slope = 2 * stats.t.sf(abs(beta[1] / se[1]), n - k)
say(f"  Slope: +0.10 automation share -> {100 * 0.1 * beta[1]:.2f} percentage points change in pay gap "
    f"(robust SE {100 * 0.1 * se[1]:.2f}), p = {p_slope:.3f}, n = {n}")
rho, p_rho = stats.spearmanr(ai.AUTOMATION_SHARE, ai.d_gap)
say(f"  Spearman rank correlation: {rho:.3f}, p = {p_rho:.3f}")

# 3. Capped top wages. BLS shows "#" instead of a number when a wage is $239,200 a year or more, so those
# jobs have no 90/10 pay gap. Nothing is estimated here: the check below uses only published BLS numbers.
# (a) Which jobs are left out of the 2022-2025 comparison, by AI group
left_out = d[~(d.RATIO_90_10_2022.notna() & d.RATIO_90_10_2025.notna())]
cnt = left_out.AI_GROUP.value_counts().reindex(order).fillna(0).astype(int)
tot = d.AI_GROUP.value_counts().reindex(order)
say()
say("Jobs left out of the 2022-2025 comparison (no pay gap in 2022 or 2025, mostly capped top wages):")
for g in order:
    say(f"  {g}: {cnt[g]} of {tot[g]} ({100 * cnt[g] / tot[g]:.1f}%)")

# (b) The same comparison with the 75th percentile in place of the 90th (BLS caps it far less often)
long = pd.read_csv(os.path.join(src, "oews_national_long.csv"))
p75 = long[long.YEAR.isin([2022, 2025])].pivot_table(index="OCC_CODE", columns="YEAR", values="A_PCT75", aggfunc="first")
p75.columns = [f"A_PCT75_{y}" for y in p75.columns]
x75 = d.merge(p75.reset_index(), on="OCC_CODE", how="left")
x75["gap75_2022"] = x75.A_PCT75_2022 / x75.A_PCT10_2022
x75["gap75_2025"] = x75.A_PCT75_2025 / x75.A_PCT10_2025
x75 = x75[x75.gap75_2022.notna() & x75.gap75_2025.notna()].copy()
x75["d75"] = 100 * (np.log(x75.gap75_2025) - np.log(x75.gap75_2022))
say()
say(f"Check with the 75th / 10th percentile pay gap, 2022-2025 (jobs used = {len(x75)}):")
for g in order:
    v = x75[x75.AI_GROUP == g].d75
    say(f"  {g}: {len(v)} jobs, mean change {v.mean():.2f}%")
cw75, cp75 = x75[x75.AI_GROUP == order[0]].d75, x75[x75.AI_GROUP == order[2]].d75
say(f"  Coworker minus copilot = {cw75.mean() - cp75.mean():.2f} percentage points, "
    f"Welch p = {stats.ttest_ind(cw75, cp75, equal_var=False)[1]:.3f}")
same = x75[x75.OCC_CODE.isin(main.OCC_CODE)]
cw75s, cp75s = same[same.AI_GROUP == order[0]].d75, same[same.AI_GROUP == order[2]].d75
say(f"  Same check on only the {len(same)} jobs in the main comparison: coworker minus copilot = "
    f"{cw75s.mean() - cp75s.mean():.2f} percentage points, Welch p = {stats.ttest_ind(cw75s, cp75s, equal_var=False)[1]:.3f}")

with open(os.path.join(out, "tests.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")

# 3. Figure: mean change in pay gap per AI group with 95% confidence intervals, both periods
plt.rcParams.update({"font.size": 10, "axes.titlesize": 10, "axes.labelsize": 10, "xtick.labelsize": 8,
                     "ytick.labelsize": 8, "legend.fontsize": 9, "legend.frameon": False,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
                     "savefig.dpi": 400, "savefig.bbox": "tight"})
labels = ["Coworker\n(AI does the work)", "Middle", "Copilot\n(AI helps)", "Little or\nno AI use"]
colors = ["#C25E00", "#6E6E6E", "#1F6FB4", "#8C8C8C"]
fig, ax = plt.subplots(figsize=(6.5, 3.6))
ax.axhline(0, color="#6B6B6B", lw=0.8, zorder=0)
for i, g in enumerate(order):
    for period, dx, filled in [("2022-2024", -0.12, False), ("2022-2025", 0.12, True)]:
        row = res[(res.period == period) & (res.group == g)].iloc[0]
        m, lo, hi = row.mean_change_gap_pct, row.ci_low, row.ci_high
        ax.errorbar(i + dx, m, yerr=[[m - lo], [hi - m]], fmt="o", ms=6.5, color=colors[i],
                    mfc=colors[i] if filled else "white", mec=colors[i], mew=1.4, elinewidth=1.4, capsize=3)
n25 = res[res.period == "2022-2025"].set_index("group").jobs
ax.set_xticks(range(4))
ax.set_xticklabels([f"{lab}\nn = {n25[g]}" for lab, g in zip(labels, order)])
ax.set_xlim(-0.6, 3.6)
ax.set_ylim(-9, 1)
ax.set_ylabel("Change in pay gap (%)\n(90th ÷ 10th percentile wage)")
ax.set_title("Pay gaps shrank least in coworker jobs and most in copilot jobs")
handles = [Line2D([], [], marker="o", ls="", color="#444444", mfc="white", mew=1.4, ms=6.5, label="2022 to 2024"),
           Line2D([], [], marker="o", ls="", color="#444444", mfc="#444444", ms=6.5, label="2022 to 2025")]
ax.legend(handles=handles, loc="lower right", handletextpad=0.3)
fig.savefig(os.path.join(out, "pay_gap_change_by_group.png"))
plt.close(fig)
print("\nWrote comparison_by_group.csv, job_level_changes_2022_2025.csv, tests.txt and pay_gap_change_by_group.png to", out)
