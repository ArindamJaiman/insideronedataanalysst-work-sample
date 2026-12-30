# Student job board | July–September 2026

Open [the one-page review](outputs/manager_report.pdf) for the October employer reminder test. The [chart](outputs/chart.png) shows hiring efficiency and volume.

## Reproduce

From the extracted insiderone-analysis folder, use Python 3.12 (tested with 3.12.8) and an activated virtual environment. On Windows PowerShell run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

On macOS or Linux use `source .venv/bin/activate` for activation. After installation the included [source CSV](https://www.insiderone.in/work-samples/data/job-board-applications.csv) supports offline execution. The pipeline reads the bundled snapshot in data/raw and regenerates data/processed and outputs. Run `python -m notebook` and select notebooks/analysis.ipynb, then Run All using the same environment. The notebook also regenerates the exports and checks every table against results.csv.

## Audit

The supplied simulation has 1,206 rows and 11 columns. Six extra copies match across all fields. Keeping the first occurrence leaves 1,200 unique applications and 11 columns. Conflicting records for one ID stop execution for review because there is no reliable update timestamp. Nine work mode labels required normalization. The cleaning log counts affected records per operation, so counts can overlap. Invalid dates, negative stipends, impossible stage sequences and invalid step or delay values stop the run. All observed delays including the 32-day maximum are retained.

## Reading outputs/results.csv

Select rows by analysis. Empty cells outside the selected analysis are inapplicable. Percentages use a 0–100 scale. Each application counts once, and one person may apply repeatedly.

- **hires** ranks the five known sources by hires per 100 applications. **role_hires** ranks sources within roles, including tied leaders. **unattributed** accounts for the 15 missing sources and zero hires. All 64 hires reconcile. Even assigning all 15 to referral would yield 13/136 (9.56%), still ahead of email.
- **standardized_pct** averages each source's role rates using the same weights across sources, based on the 1,185 known-source applications. Referral remains first at 11.17%. The order holds after adjustment, with no uniform reversal across roles. Design referrals produced just 3 hires from 13 applications. The referral and email intervals overlap. Small groups make precise rankings uncertain.
- **shortlists** counts shortlisted applications as successes. Four steps define completion. The difference is complete minus incomplete in percentage points, divided by the incomplete rate and multiplied by 100 for relative gain. Wilson 95% intervals describe individual rates assuming independent applications. Shared employers or repeat applicants could increase uncertainty.
- **quarter** and **jul_aug** split positive monthly stipends from zero. Pending means no recorded reply yet. The pending denominator includes all applications in each group. Means, medians and linearly interpolated quartiles use only observed delays. **differences** reports unpaid minus paid for wait times and pending shares.
- Some recorded delays imply October replies. The cutoff is unknown. Removing September leaves a 4.39-day mean gap and a 17.69 percentage point pending gap. This checks sensitivity to recent applications. Unobserved slow replies may still affect both groups. Employer and role differences may also influence results.
