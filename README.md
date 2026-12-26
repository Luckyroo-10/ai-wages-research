# AI and wages: data and code

Saul Martinez's independent research project. This repository holds the data, the code, and the results.

**Research question:** Among U.S. occupations, did the pay gap between entry-level and experienced workers grow more between 2022 and 2025 in occupations where AI is mostly used to automate tasks than in occupations where AI is mostly used to assist workers?

**Theory tested:** Ide and Talamàs (2025), "Artificial Intelligence in the Knowledge Economy," *Journal of Political Economy* 133(12).

**The two groups:** "Coworker" jobs are the third of AI-using jobs with the highest automation share. "Copilot" jobs are the third with the lowest. The names are relative: automation is more than half of AI use in 50 of the 130 coworker jobs.

## Main result

Pay gaps (90th ÷ 10th percentile wage) shrank in all four groups from 2022 to 2025. Nationally, they shrank least in coworker jobs (−3.79%) and most in copilot jobs (−6.23%), a difference of 2.45 percentage points (Welch t-test, p = 0.040).

![Change in pay gap by AI group](ai-wages-data-work/results/pay_gap_change_by_group.png)

## Checks

| Check | Coworker minus copilot | p-value |
|---|---|---|
| Main result: national, 2022 to 2025 | +2.45 | 0.040 |
| Halves instead of thirds | +1.74 | 0.046 |
| Weighted by number of workers | +2.48 | 0.190 |
| 75th percentile instead of 90th | +1.88 | 0.074 |
| Same skill tier (BLS education) | +1.94 | 0.107 |
| Inside the same industry | −0.06 | 0.962 |
| Before ChatGPT, 2019 to 2022 | −1.07 | 0.450 |
| New Mexico, 2022 to 2025 | −4.26 | 0.202 |

## Before and after ChatGPT

Coworker and copilot pay gaps moved together from 2019 through 2024 and split in 2025. On the same 726 jobs, the difference was −1.07 points before ChatGPT (p = 0.450) and +2.57 points after (p = 0.047). The change from before to after (3.64 points) is not statistically clear (p = 0.112).

**Limit:** BLS [does not encourage](https://www.bls.gov/oes/oes_ques.htm) comparing this survey across years, because each estimate pools three years of data. It also changed its method in May 2021, so part of the drop from 2019 to 2022 may come from the new method. The comparison between coworker and copilot jobs uses the same survey and years for both groups.

![Pay gap by year](ai-wages-data-work/results/pay_gap_by_year.png)

## What it means

The national pattern fits the theory and appears only after ChatGPT. It holds when jobs are split into halves instead of thirds. But it is not strong: it weakens after accounting for skill level, and it disappears inside industries and in New Mexico. The national pattern seems to come from pay differences between industries, not from AI changing pay ladders inside workplaces. The evidence that AI caused it is weak.

## Where things are

Everything is in the [ai-wages-data-work](ai-wages-data-work) folder:

- [START_HERE.md](ai-wages-data-work/START_HERE.md): what each file is and how to rebuild everything
- [scripts](ai-wages-data-work/scripts): the Python code, run in order 1 to 9
- [data](ai-wages-data-work/data): the finished datasets
- [results](ai-wages-data-work/results): every test result and both figures

All data is real, published data from BLS and Anthropic. The data was built in Python with help from Claude.
