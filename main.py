from pathlib import Path
import pandas as pd

from src.clean_data import clean
from src.analysis import analyze
from src.visualization import chart
from src.generate_report import report

ROOT = Path(__file__).resolve().parent


def run():
    out = ROOT / "outputs"
    processed = ROOT / "data/processed"
    out.mkdir(exist_ok=True)
    processed.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(ROOT / "data/raw/job-board-applications.csv", dtype="string")
    cleaned, log = clean(raw)
    tables = analyze(cleaned)
    cleaned.to_csv(processed / "cleaned_applications.csv", index=False)
    log.to_csv(out / "cleaning_log.csv", index=False)
    results = pd.concat([table.reset_index().assign(analysis=name)
                         for name, table in tables.items()], ignore_index=True)
    results[["analysis", *results.columns.drop("analysis")]].to_csv(out / "results.csv", index=False,
                                                       float_format="%.8f")
    chart(tables["hires"], out / "chart.png")
    report(tables, out / "chart.png", out / "manager_report.pdf")
    print(f"{len(raw)} records -> {len(cleaned)} unique applications")
    return tables


if __name__ == "__main__":
    run()

