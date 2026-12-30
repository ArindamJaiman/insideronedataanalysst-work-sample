from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.utils import simpleSplit
from .visualization import NAVY, SLATE, TEAL


def report(tables, image, path):
    pdf = Canvas(str(path), pagesize=(612, 792), invariant=1)
    pdf.setTitle("Student job board | Quarterly hiring review")
    pdf.setAuthor("Analytics")
    pdf.setCreator("ReportLab")

    def line(y, message, size=11, color=NAVY, bold=False):
        font = "Helvetica-Bold" if bold else "Helvetica"
        assert pdf.stringWidth(message, font, size) <= 534 and y >= 30
        pdf.setFont(font, size)
        pdf.setFillColor(color)
        pdf.drawString(39, y, message)

    def section(y, title, body):
        line(y, title, 13, TEAL, True)
        y -= 17
        for part in simpleSplit(body, "Helvetica", 11, 532):
            line(y, part)
            y -= 15
        return y - 17

    sources = tables["hires"]
    leader = sources.index[0].title()
    volume = sources.successes.idxmax()
    roles = tables["role_hires"]
    winners = roles[roles["rank"] == 1].reset_index()
    wins = winners[winners.source == sources.index[0]]
    a, b = tables["shortlists"].loc[["Complete", "Incomplete"]].to_numpy()[:, 2]
    paid, unpaid = tables["quarter"].loc["Paid"], tables["quarter"].loc["Unpaid"]
    diff = tables["differences"].value
    total = tables["quarter"].applications.sum()
    missing = tables["unattributed"].applications.sum()

    line(752, "INSIDERONE    /    STUDENT JOB BOARD                                       JUL - SEP 2026", 10, TEAL, True)
    line(718, "Unpaid roles keep applicants waiting", 26, NAVY, True)
    line(694, f'Of {total:,} applications, {total - tables["quarter"].replies.sum()} still awaited a reply. Unpaid roles accounted for {unpaid.applications - unpaid.replies:.0f} of them.', 13)
    line(676, f"{leader} had the highest hire rate. {volume.title()} delivered the most hires ({sources.loc[volume, 'successes']}).", 13)
    pdf.drawImage(ImageReader(str(image)), 39, 414, width=534, height=534 * 4.25 / 9)
    y = section(405, "The leading source depends on the role",
                f"{leader} led in {' and '.join(wins.role_category)}. " +
                " ".join(f"{source.title()} led in {' and '.join(group.role_category)}."
                         for source, group in winners[winners.source != sources.index[0]].groupby("source")) +
                f" The smallest winning group had just {winners.applications.min()} applications. "
                f"With only {sources.successes.sum()} attributed hires and {missing} missing sources, "
                "the rankings are too uncertain for a broad budget shift.")
    y = section(y, "Four completed steps correlate with more shortlists",
                f"Employers shortlisted {a:.1f}% of applicants who finished all four steps and {b:.1f}% of those "
                f"who stopped earlier. The gap was {diff.shortlist_gap_pp:.1f} percentage points "
                f"({diff.relative_gain_pct:.0f}% higher relative to incomplete applications). "
                "Applicant motivation could influence both outcomes, so the gap does not establish a causal effect.")
    y = section(y, "Unpaid roles reply later and less often",
                f"Among applicants who received a reply, the median wait was {unpaid.median_days:.0f} days for unpaid roles "
                f"and {paid.median_days:.0f} for paid roles. Average waits were {unpaid.mean_days:.1f} and {paid.mean_days:.1f} days. "
                f"Across all applications, {unpaid.pending_pct:.1f}% for unpaid roles and {paid.pending_pct:.1f}% for paid roles "
                f"still awaited a reply, a {diff.quarter_unpaid_minus_paid_pending_pp:.1f}-point gap. "
                f"Late September applicants may have had less time. Excluding September leaves a "
                f"{diff.jul_aug_unpaid_minus_paid_pending_pp:.1f}-point gap.")
    section(y, "October test  /  Remind employers on day three",
            "Randomly assign half of employers offering unpaid roles to receive a reminder for applications "
            "still pending after three days. Compare the share unanswered after seven days across both groups "
            "once every application has had a full week.")
    pdf.showPage()
    pdf.save()
