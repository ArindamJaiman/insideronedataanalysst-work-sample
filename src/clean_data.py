import pandas as pd


def clean(raw):
    data = raw.copy()
    log = []

    def record(operation, count):
        log.append((operation, int(count), len(data), len(data.columns)))

    def check(issue, mask):
        record(issue, mask.sum())
        if mask.any():
            raise ValueError(f"{issue} in {mask.sum()} rows")

    record("Input", len(raw))
    record("Repeated IDs beyond first", data.application_id.duplicated().sum())
    duplicates = data.duplicated()
    data = data.loc[~duplicates].copy()
    record("Remove identical copies", duplicates.sum())
    check("Conflicting IDs", data.application_id.duplicated(False))

    categories = {
        "role_category": "Software Operations Design Data Marketing Finance",
        "work_mode": "on_site hybrid remote",
        "source": "search social email referral college",
        "shortlisted": "yes no",
        "interviewed": "yes no",
        "hired": "yes no",
    }
    for col in ["application_id", "applied_on", *categories]:
        original = data[col]
        stripped = original.str.strip()
        record(f"Trim {col}", original.ne(stripped).fillna(False).sum())
        data[col] = stripped.replace("", pd.NA)
    for col in data:
        record(f"Missing {col} after deduplication", data[col].isna().sum())
    check("Missing required fields", data.drop(columns=["source", "days_to_first_reply"]).isna().any(axis=1))
    check("Invalid ID", ~data.application_id.str.fullmatch(r"A\d+"))
    for col, allowed in categories.items():
        original = data[col]
        values = original.str.lower().str.replace("-", "_", regex=False)
        if col == "role_category":
            values = values.str.title()
        record(f"Standardize case and separators in {col}", original.ne(values).fillna(False).sum())
        if col == "source":
            record("Label absent source unknown", values.isna().sum())
            values = values.fillna("unknown")
            allowed += " unknown"
        check(f"Unexpected {col}", ~values.isin(allowed.split()))
        data[col] = values

    date = pd.to_datetime(data.applied_on, format="%Y-%m-%d", errors="coerce")
    check("Invalid or outside quarter", ~date.between("2026-07-01", "2026-09-30"))
    data["applied_on"] = date
    record("Parse application dates", len(data))
    for col in ["steps_done", "stipend_inr_month", "days_to_first_reply"]:
        numbers = pd.to_numeric(data[col], errors="raise")
        check(f"Negative or fractional {col}", (numbers < 0) | (numbers % 1 != 0))
        data[col] = numbers.astype("Int64")
        record(f"Validate integer format for {col}", numbers.count())
    check("Steps above four", data.steps_done > 4)
    check("Interview without shortlist", data.interviewed.eq("yes") & data.shortlisted.eq("no"))
    check("Hire without interview", data.hired.eq("yes") & data.interviewed.eq("no"))
    check("Shortlisted without reply", data.shortlisted.eq("yes") & data.days_to_first_reply.isna())
    record("Keep blank delays as pending", data.days_to_first_reply.isna().sum())
    record("Classify zero as unpaid in analysis", data.stipend_inr_month.eq(0).sum())
    record("Retain replies over 14 days", data.days_to_first_reply.gt(14).sum())
    record("Output", len(data))
    return data, pd.DataFrame(log, columns=["operation", "affected_rows", "rows", "columns"])
