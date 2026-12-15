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

**scripts/**: the Python code that built the datasets, run in order

| Script | What it does |
|---|---|
| 1_build_wages.py | Combines the BLS national pay files and calculates each job's pay gap |
| 2_build_ai_groups.py | Turns the Anthropic data into an automation share per job, translates job codes, and makes the four AI groups |
| 3_add_job_zones.py | Adds each job's O\*NET Job Zone |
| 4_build_new_mexico.py | Pulls New Mexico rows from the BLS state files |
| 5_compare_groups.py | The main comparison: change in the pay gap by AI group, the coworker vs copilot tests, the robustness checks, and the figure |

**results/**: what script 5 makes

| File | What's inside |
|---|---|
| comparison_by_group.csv | Average change in the pay gap for each AI group, 2022 to 2025 and 2022 to 2024 |
| job_level_changes_2022_2025.csv | Each job's change in pay gap, entry-level pay, median pay, and experienced pay |
| tests.txt | Coworker vs copilot t-tests, rank test, trimmed means, automation-share slope, rank correlation |
| pay_gap_change_by_group.png | The figure of the results |

The scripts were tested: scripts 1 to 4 rebuild the files in data/ exactly, and script 5 gives the same numbers as the results reported in the project.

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
3. Make an empty folder called `output`.
4. From the `scripts` folder, run:
   ```
   python3 1_build_wages.py ../inputs ../output
   python3 2_build_ai_groups.py ../inputs ../output
   python3 3_add_job_zones.py "../inputs/Job Zones.xlsx" ../output
   python3 4_build_new_mexico.py ../inputs ../output
   python3 5_compare_groups.py ../output ../results
   ```

To run only the comparison on the finished data in this folder, skip steps 2 to 4 and run, from the `scripts` folder:
   ```
   python3 5_compare_groups.py ../data ../results
   ```

## Where the inputs come from

- BLS pay data: https://www.bls.gov/oes/tables.htm
- Anthropic Economic Index (March 2025 release): https://huggingface.co/datasets/Anthropic/EconomicIndex/tree/main/release_2025_03_27
- BLS crosswalk: https://www.bls.gov/soc/2018/crosswalks.htm
- O\*NET Job Zones: https://www.onetcenter.org/database.html

The data was built in Python with help from Claude.
