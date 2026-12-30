import pandas as pd
from scipy.stats import binomtest


def rates(frame, groups, outcome):
    table = frame.groupby(groups)[outcome].agg(applications="size", successes="sum")
    table["rate_pct"] = table.successes / table.applications * 100
    intervals = [binomtest(int(k), int(n)).proportion_ci(method="wilson")
                 for n, k in zip(table.applications, table.successes)]
    table["low95_pct"] = [ci.low * 100 for ci in intervals]
    table["high95_pct"] = [ci.high * 100 for ci in intervals]
    return table


def responses(frame):
    grouped = frame.groupby("pay").days_to_first_reply
    stats = grouped.agg(applications="size", replies="count", mean_days="mean",
                        median_days="median")
    stats["p25_days"] = grouped.quantile(.25)
    stats["p75_days"] = grouped.quantile(.75)
    stats["pending_pct"] = 100 * (1 - stats.replies / stats.applications)
    return stats


def analyze(data):
    frame = data.assign(hire=data.hired.eq("yes"), shortlist=data.shortlisted.eq("yes"),
                        complete=data.steps_done.eq(4).map({True: "Complete", False: "Incomplete"}),
                        pay=data.stipend_inr_month.gt(0).map({True: "Paid", False: "Unpaid"}))
    known = frame[frame.source != "unknown"]
    overall = rates(known, ["source"], "hire").sort_values("rate_pct", ascending=False)
    detail = rates(known, ["role_category", "source"], "hire")
    detail["rank"] = detail.groupby(level=0).rate_pct.rank(ascending=False, method="min")
    weights = known.role_category.value_counts(normalize=True)
    overall["standardized_pct"] = detail.rate_pct.unstack().mul(weights, axis=0).sum(skipna=False)
    assert detail.groupby(level=1).applications.sum().equals(overall.applications.sort_index())
    assert detail.successes.sum() == overall.successes.sum() == known.hire.sum()

    steps = rates(frame, ["complete"], "shortlist")
    full, partial = steps.loc["Complete"], steps.loc["Incomplete"]
    gap = full.rate_pct - partial.rate_pct
    changes = {"shortlist_gap_pp": gap, "relative_gain_pct": gap / partial.rate_pct * 100}

    tables = {"hires": overall, "role_hires": detail,
              "unattributed": rates(frame[frame.source == "unknown"], ["role_category"], "hire"),
              "shortlists": steps}
    for period, subset in [("quarter", frame), ("jul_aug", frame[frame.applied_on < "2026-09-01"])]:
        stats = responses(subset)
        tables[period] = stats
        delta = stats.loc["Unpaid"] - stats.loc["Paid"]
        for metric in ["mean_days", "median_days", "pending_pct"]:
            changes[period + "_unpaid_minus_paid_" + metric.replace("pct", "pp")] = delta[metric]
        assert stats.replies.sum() == subset.days_to_first_reply.count()
        assert stats.applications.sum() == len(subset)

    assert steps.applications.sum() == len(frame)
    assert steps.successes.sum() == frame.shortlist.sum()
    assert overall.applications.sum() + tables["unattributed"].applications.sum() == len(frame)
    tables["differences"] = pd.Series(changes, name="value").rename_axis("metric").to_frame()
    return tables
