# AI and wages: data work so far

Saul Martinez's research project. Everything needed to see or rebuild the data.

## What's in this folder

**data/**: the finished datasets

| File | What's inside |
|---|---|
| ai_wages_merged.csv | Main file. 861 jobs: pay 2019 to 2025, AI use, AI group, Job Zone |
| ai_wages_new_mexico.csv | New Mexico pay 2022 to 2025, with each job's AI group |
| oews_national_long.csv | National pay data, one row per job per year |
| oews_national_wide.csv | National pay data, one row per job with every year side by side |
| README_ai_wages_merged.md | What every column means and how the AI measures were built |
| job_skill_tiers.csv | Each job's typical entry education (BLS Table 1.2) and skill tier, made by script 6 |
| industry_pay_gap_changes_2022_2025.csv | Each job's 90/10 pay gap inside each industry, 2022 and 2025, made by script 6 |

**scripts/**: the Python code that built the datasets, run in order

| Script | What it does |
|---|---|
| 1_build_wages.py | Combines the BLS national pay files and calculates each job's pay gap |
| 2_build_ai_groups.py | Turns the Anthropic data into an automation share per job, translates job codes, and makes the four AI groups |
| 3_add_job_zones.py | Adds each job's O\*NET Job Zone |
| 4_build_new_mexico.py | Pulls New Mexico rows from the BLS state files |
| 5_compare_groups.py | The main comparison: change in the pay gap by AI group, the coworker vs copilot tests, the robustness checks, and the figure |
| 6_mentor_checks.py | The mentor's two checks: the comparison within skill tiers (BLS education) and within industries (OEWS by industry) |
| 7_pre_chatgpt_check.py | Checks whether coworker and copilot jobs were already moving apart before ChatGPT (2019 to 2022), and the year-by-year pattern |
| 8_new_mexico.py | The same coworker vs copilot comparison with New Mexico pay data |
| 9_more_robustness.py | Two more checks: halves instead of thirds, and weighting jobs by number of workers |

**results/**: what scripts 5 to 9 make

| File | What's inside |
|---|---|
| comparison_by_group.csv | Average change in the pay gap for each AI group, 2022 to 2025 and 2022 to 2024 |
| job_level_changes_2022_2025.csv | Each job's change in pay gap, entry-level pay, median pay, and experienced pay |
| tests.txt | Coworker vs copilot t-tests, rank test, trimmed means, automation-share slope, rank correlation |
| pay_gap_change_by_group.png | The figure of the results |
| mentor_checks.txt | Skill-tier check and industry check (script 6) |
| pre_chatgpt_check.txt | Before vs after ChatGPT, and the year-by-year pay gaps (script 7) |
| pay_gap_by_year.png | Line graph of the year-by-year pay gaps, 2019 to 2025 (script 7) |
| new_mexico.txt | The comparison with New Mexico pay data (script 8) |
| more_robustness.txt | Halves instead of thirds, and weighting by workers (script 9) |

The scripts were tested: scripts 1 to 4 rebuild the files in data/ exactly, scripts 5 to 9 give the same numbers as the results reported in the project, and script 6 gives the same results whether it starts from the raw BLS files or from its saved files in data/.

## How to rebuild it on a Mac

1. Install the tools once, in Terminal:
   ```
   python3 -m pip install pandas openpyxl scipy matplotlib
   ```
2. Make a folder called `inputs` and put these downloads in it, with these exact names:
   - BLS national files: `national_M2019_dl.xlsx` through `national_M2025_dl.xlsx`
   - BLS state files: `state_M2022_dl.xlsx` through `state_M2025_dl.xlsx`
   - Anthropic: `automation_vs_augmentation_by_task.csv`, `task_pct_v2.csv`, `onet_task_statements.csv`
   - BLS crosswalk: `soc_2010_to_2018_crosswalk.xlsx`
   - O\*NET: `Job Zones.xlsx`
   - BLS Employment Projections: `occupation.xlsx` (has Table 1.2)
   - BLS by industry: `natsector_M2022_dl.xlsx`, `natsector_M2025_dl.xlsx`, `nat3d_M2022_dl.xlsx`, `nat3d_M2025_dl.xlsx` (inside `oesm22in4.zip` and `oesm25in4.zip`)
3. Make an empty folder called `output`.
4. From the `scripts` folder, run:
   ```
   python3 1_build_wages.py ../inputs ../output
   python3 2_build_ai_groups.py ../inputs ../output
   python3 3_add_job_zones.py "../inputs/Job Zones.xlsx" ../output
   python3 4_build_new_mexico.py ../inputs ../output
   python3 5_compare_groups.py ../output ../results
   python3 6_mentor_checks.py ../inputs ../output ../results
   python3 7_pre_chatgpt_check.py ../output ../results
   python3 8_new_mexico.py ../output ../results
   python3 9_more_robustness.py ../output ../results
   ```

To run only the comparisons on the finished data in this folder, skip steps 2 to 4 and run, from the `scripts` folder:
   ```
   python3 5_compare_groups.py ../data ../results
   python3 6_mentor_checks.py ../inputs ../data ../results
   python3 7_pre_chatgpt_check.py ../data ../results
   python3 8_new_mexico.py ../data ../results
   python3 9_more_robustness.py ../data ../results
   ```
(If the `inputs` folder doesn't have the raw files, script 6 uses its saved files in `data/`.)

## Where the inputs come from

- BLS pay data: https://www.bls.gov/oes/tables.htm
- Anthropic Economic Index (March 2025 release): https://huggingface.co/datasets/Anthropic/EconomicIndex/tree/main/release_2025_03_27
- BLS crosswalk: https://www.bls.gov/soc/2018/crosswalks.htm
- O\*NET Job Zones: https://www.onetcenter.org/database.html
- BLS Employment Projections Table 1.2 (2025–35 release): https://www.bls.gov/emp/tables/occupational-projections-and-characteristics.htm
- BLS by industry: https://www.bls.gov/oes/special-requests/oesm22in4.zip and https://www.bls.gov/oes/special-requests/oesm25in4.zip

The data was built in Python with help from Claude.
