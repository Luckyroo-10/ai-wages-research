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

# 4. Figure: the year-by-year table as a line graph, with 95% confidence bands for coworker and copilot
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 10, "axes.titlesize": 10, "axes.labelsize": 10, "xtick.labelsize": 8,
                     "ytick.labelsize": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlelocation": "left", "savefig.dpi": 400, "savefig.bbox": "tight"})
labels = {order[0]: "Coworker", order[1]: "Middle", order[2]: "Copilot", order[3]: "Little or no AI use"}
colors = {order[0]: "#C25E00", order[1]: "#6E6E6E", order[2]: "#1F6FB4", order[3]: "#8C8C8C"}
text_col = {order[0]: "#A34F00", order[1]: "#555555", order[2]: "#1F6FB4", order[3]: "#767676"}
label_y = {order[0]: -3.15, order[3]: -4.1, order[1]: -5.05, order[2]: -6.1}
fig, ax = plt.subplots(figsize=(6.3, 3.6))
ax.axhline(0, color="#B0B0B0", lw=0.8, zorder=0)
ax.axvline(2022.5, color="#6B6B6B", lw=1, ls="--", zorder=0)
ax.text(2022.56, 9.3, "ChatGPT released\n(Nov 2022)", fontsize=8, color="#6B6B6B", va="top", ha="left")
for g in [order[3], order[1], order[0], order[2]]:
    v = yy[yy.AI_GROUP == g]
    rel = np.column_stack([100 * (np.log(v[f"RATIO_90_10_{y}"]) - np.log(v.RATIO_90_10_2022)) for y in years])
    mean, se = rel.mean(0), rel.std(0, ddof=1) / np.sqrt(len(v))
    focal = g in (order[0], order[2])
    if focal:
        ax.fill_between(years, mean - 1.96 * se, mean + 1.96 * se, color=colors[g], alpha=0.14, lw=0)
    lw = 2.2 if focal else 1.2
    ax.plot(years[:2], mean[:2], color=colors[g], lw=lw, ls=":", zorder=3 if focal else 2)  # 2020 is left out
    ax.plot(years[1:], mean[1:], color=colors[g], lw=lw, marker="o", ms=4.5 if focal else 3.2, zorder=3 if focal else 2)
    ax.text(2025.12, label_y[g], labels[g], color=text_col[g], fontsize=9, va="center", ha="left",
            fontweight="bold" if focal else "normal")
ax.set_xticks(years)
ax.set_xlim(2018.8, 2025.1)
ax.set_ylabel("Pay gap compared with 2022 (%)\n(90th ÷ 10th percentile wage)")
ax.set_title("Coworker and copilot pay gaps moved together until 2024, then split in 2025")
fig.savefig(os.path.join(out, "pay_gap_by_year.png"))
plt.close(fig)
print("\nWrote pre_chatgpt_check.txt and pay_gap_by_year.png to", out)
