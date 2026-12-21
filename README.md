# AI and wages: data and code

Saul Martinez's independent research project. This repository holds the data, the code, and the results.

**Research question:** Among U.S. occupations, did the pay gap between entry-level and experienced workers grow more between 2022 and 2025 in occupations where AI is mostly used to automate tasks than in occupations where AI is mostly used to assist workers?

**Theory tested:** Ide and Talamàs (2025), "Artificial Intelligence in the Knowledge Economy," *Journal of Political Economy* 133(12).

## Main result so far

Pay gaps (90th ÷ 10th percentile wage) shrank in all four groups from 2022 to 2025. Nationally, they shrank least in coworker jobs (−3.79%) and most in copilot jobs (−6.23%), a difference of 2.45 percentage points (Welch t-test, p = 0.040).

- Before ChatGPT (2019 to 2022), there was no such difference: −1.07 points (p = 0.450)

The difference weakens in later checks and disappears within industries:

- Using the 75th percentile instead of the 90th: 1.88 points (p = 0.074)
- Comparing only jobs with the same education level (BLS skill tiers): 1.94 points (p = 0.107)
- Comparing pay gaps inside the same industry: −0.06 points (p = 0.962)

So the national pattern seems to come from pay differences between industries, not from AI changing pay ladders inside workplaces. Every test is in `results/tests.txt` and `results/mentor_checks.txt`.

![Change in pay gap by AI group](ai-wages-data-work/results/pay_gap_change_by_group.png)

## Where things are

Everything is in the [ai-wages-data-work](ai-wages-data-work) folder:

- [START_HERE.md](ai-wages-data-work/START_HERE.md): what each file is and how to rebuild everything
- [scripts](ai-wages-data-work/scripts): the Python code, run in order 1 to 6
- [data](ai-wages-data-work/data): the finished datasets
- [results](ai-wages-data-work/results): group results, every test, the mentor's checks, and the figure

All data is real, published data from BLS and Anthropic. The data was built in Python
