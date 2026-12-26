# ai_wages_merged.csv: guide

One row per occupation (861 rows). BLS wage data for May 2019 to May 2025, matched to AI usage from the Anthropic Economic Index.

## Sources

- **Wages and employment:** BLS Occupational Employment and Wage Statistics (OEWS), national files, May 2019 to May 2025, and state files for May 2022 to May 2025 (New Mexico).
- **AI usage:** Anthropic Economic Index, release of March 27, 2025: `automation_vs_augmentation_by_task.csv`, `task_pct_v2.csv`, `onet_task_statements.csv`.
- **Code translation:** BLS 2010 to 2018 SOC crosswalk (`soc_2010_to_2018_crosswalk.xlsx`).
- **Job preparation:** O\*NET Job Zones (`Job Zones.xlsx`), from the O\*NET database.

## Columns

| Column | Meaning |
|---|---|
| OCC_CODE, OCC_TITLE | BLS occupation code (2018 SOC) and name |
| TOT_EMP_YYYY | Number of workers in that year |
| A_PCT10_YYYY | 10th percentile annual wage (entry-level pay) |
| A_MEDIAN_YYYY | Median annual wage |
| A_PCT90_YYYY | 90th percentile annual wage (experienced pay) |
| RATIO_90_10_YYYY | 90th percentile wage divided by 10th percentile wage (the pay gap). Blank when BLS caps the 90th percentile. The May 2025 national file reports high wages in full, with no cap, so 2025 has no blanks; jobs capped in earlier years still lack a 2022 gap |
| TOPCODED_ANY_YEAR | TRUE if the 90th percentile was capped in any year |
| IN_ALL_YEARS | TRUE if the occupation appears in all seven years (2019 to 2025) |
| AI_USAGE_PCT | Share of all Claude conversations in the sample linked to this occupation's tasks (all occupations sum to about 100) |
| N_AI_TASKS | Number of the occupation's tasks that show up in the AI data |
| HAS_AI_TASKS | TRUE if any of its tasks show up in the AI data |
| CLASSIFIED_USE | AI usage that Anthropic classified as automation or augmentation |
| AUTOMATION_SHARE | Automation use divided by classified use, from 0 to 1. Higher means AI does the work more often |
| AI_GROUP | Group used in the analysis (see below) |
| JOB_ZONE | O\*NET Job Zone: how much education and experience the job needs (2 = very little to some preparation, 5 = extensive). In February 2026 (O\*NET 30.2), O\*NET combined the old Zones 1 and 2 into one level, "Job Zone 1–2," which this file codes as 2. Blank for most "All Other" catch-all codes, which O\*NET doesn't rate. When several O\*NET codes fall under one BLS code, the main (.00) code's zone is used, otherwise their average |

## How the AI measures were built

1. **Automation vs. augmentation (Anthropic's definitions).** Automation = "directive" + "feedback loop" conversations, where the AI completes the task. Augmentation = "task iteration" + "validation" + "learning" conversations, where the person works with the AI.
2. **Tasks to occupations.** Each task's share of conversations was assigned to the occupations that list that task in O\*NET. A task listed under several occupations was split equally among them.
3. **Old codes to new codes.** The Anthropic files use 2010 SOC codes and BLS uses 2018 codes. The BLS crosswalk translated them. When one old occupation split into several new ones, its AI usage was divided by each new occupation's May 2022 employment.
4. **Combined BLS codes.** BLS codes ending in 0 (for example 13-1020) cover every 2018 code that starts with the same six characters.
5. **Groups.** Only occupations BLS reports in both 2022 and 2024 are grouped (830). Those with classified AI use below 0.01% of conversations are "little or no AI use" (439). The rest (391) are split into thirds by AUTOMATION_SHARE:
   - **assistance-heavy (copilot):** automation share below 0.323
   - **middle:** 0.323 to 0.407
   - **automation-heavy (coworker):** above 0.407

After translation, 97.4% of the AI usage in the Anthropic data lands on an occupation in the 2022 and 2024 BLS data.

## New Mexico file (ai_wages_new_mexico.csv)

New Mexico rows from the BLS OEWS state files for May 2022 to May 2025, one row per occupation. Columns starting with `NM_` are New Mexico values, and `US_RATIO_90_10_YYYY` columns are the national pay gap for the same job. AI_GROUP, AUTOMATION_SHARE, AI_USAGE_PCT, and JOB_ZONE come from the national file, since AI usage data isn't available by state. 571 New Mexico occupations have a pay gap in both 2022 and 2024, and 572 in both 2022 and 2025. Compare the New Mexico change with the national change over the same years. State files still cap high wages in 2025.

## Limitations to mention in the paper

- The AI data shows how people use Claude on tasks that resemble an occupation's tasks, not how workers in that occupation use AI.
- It covers one AI product in one period (early 2025).
- Occupations with little AI use have noisy automation shares.
- When BLS caps high wages, the pay gap for top-paid jobs (lawyers, doctors) is missing. The 75th-to-25th percentile ratio is a backup measure.
- May 2020 is distorted by COVID job losses.
- BLS does not encourage using this survey to track changes over time. Each estimate pools three years of data, so changes show up slowly. BLS also changed its estimation method in May 2021, so 2019 and 2020 are not directly comparable with later years. See https://www.bls.gov/oes/oes_ques.htm.
- BLS stopped capping high wages in the May 2025 national file, so 2025 top-end wages aren't directly comparable with earlier capped years. Use only jobs with a pay gap in both years being compared.
