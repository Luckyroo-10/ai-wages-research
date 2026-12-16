# AI and wages: data and code

Saul Martinez's independent research project. This repository holds the data, the code, and the main results.

**Research question:** Between 2022 and 2025, did the pay gap between entry-level and experienced workers grow more in U.S. jobs where AI mostly automates tasks than in jobs where AI mostly assists workers?

**Theory tested:** Ide and Talamàs (2025), "Artificial Intelligence in the Knowledge Economy," *Journal of Political Economy* 133(12).

## Main result so far

Pay gaps (90th ÷ 10th percentile wage) shrank in all four groups from 2022 to 2025. They shrank least in coworker jobs (−3.79%) and most in copilot jobs (−6.23%). The difference is 2.45 percentage points (Welch t-test, p = 0.040). The direction fits the theory, but the evidence is modest: a rank test gives p = 0.086.

![Change in pay gap by AI group](ai-wages-data-work/results/pay_gap_change_by_group.png)

## Where things are

Everything is in the [ai-wages-data-work](ai-wages-data-work) folder:

- [START_HERE.md](ai-wages-data-work/START_HERE.md): what each file is and how to rebuild everything
- [scripts](ai-wages-data-work/scripts): the Python code, run in order 1 to 5
- [data](ai-wages-data-work/data): the finished datasets
- [results](ai-wages-data-work/results): group results, every test (tests.txt), and the figure
