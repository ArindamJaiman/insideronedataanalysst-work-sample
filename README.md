# Student job board | July–September 2026

## Team note — Running the job board analysis

Hi team, you can read the [one-page report](outputs/manager_report.pdf), view the [chart](outputs/chart.png), or check the [results table](outputs/results.csv) directly on GitHub.

### Set up once on Windows

Install Python 3.12, extract [Data_Analyst_Work_Sample.zip](Data_Analyst_Work_Sample.zip), and open PowerShell in the extracted `insiderone-analysis` folder. If you cloned the repository, open PowerShell in the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Refresh the analysis

Run this command from the same folder whenever you want to regenerate the files.

```powershell
.\.venv\Scripts\python.exe main.py
```

The [source CSV](https://www.insiderone.in/work-samples/data/job-board-applications.csv) is included in `data/raw`, so you can run offline after setup. The report, chart, results, and [cleaning log](outputs/cleaning_log.csv) go into `outputs`. The [cleaned CSV](data/processed/cleaned_applications.csv) goes into `data/processed`.

### Explore the calculations

Run `.\.venv\Scripts\python.exe -m notebook`, open [notebooks/analysis.ipynb](notebooks/analysis.ipynb), and select **Run All**. The notebook refreshes the outputs and checks each table against `results.csv`.

### macOS and Linux

Create the environment with `python3.12 -m venv .venv` and activate it with `source .venv/bin/activate`. Run `python -m pip install -r requirements.txt` once. Use `python main.py` to refresh the analysis or `python -m notebook` to open Jupyter.

## Audit

The supplied simulation has 1,206 rows and 11 columns. Six extra copies match across all fields. Keeping the first occurrence leaves 1,200 unique applications and 11 columns. Conflicting records for one ID stop execution for review because there is no reliable update timestamp. Nine work mode labels required normalization. The cleaning log counts affected records per operation, so counts can overlap. Invalid dates, negative stipends, impossible stage sequences and invalid step or delay values stop the run. All observed delays including the 32-day maximum are retained.

## Reading outputs/results.csv

Select rows by analysis. Empty cells outside the selected analysis are inapplicable. Percentages use a 0–100 scale. Each application counts once, and one person may apply repeatedly.

- **hires** ranks the five known sources by hires per 100 applications. **role_hires** ranks sources within roles, including tied leaders. **unattributed** accounts for the 15 missing sources and zero hires. All 64 hires reconcile. Even assigning all 15 to referral would yield 13/136 (9.56%), still ahead of email.
- **standardized_pct** averages each source's role rates using the same weights across sources, based on the 1,185 known-source applications. Referral remains first at 11.17%. The order holds after adjustment, with no uniform reversal across roles. Design referrals produced just 3 hires from 13 applications. The referral and email intervals overlap. Small groups make precise rankings uncertain.
- **shortlists** counts shortlisted applications as successes. Four steps define completion. The difference is complete minus incomplete in percentage points, divided by the incomplete rate and multiplied by 100 for relative gain. Wilson 95% intervals describe individual rates assuming independent applications. Shared employers or repeat applicants could increase uncertainty.
- **quarter** and **jul_aug** split positive monthly stipends from zero. Pending means no recorded reply yet. The pending denominator includes all applications in each group. Means, medians and linearly interpolated quartiles use only observed delays. **differences** reports unpaid minus paid for wait times and pending shares.
- Some recorded delays imply October replies. The cutoff is unknown. Removing September leaves a 4.39-day mean gap and a 17.69 percentage point pending gap. This checks sensitivity to recent applications. Unobserved slow replies may still affect both groups. Employer and role differences may also influence results.
