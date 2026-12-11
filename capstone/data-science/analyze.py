from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import mannwhitneyu


OUTPUT_DIR = Path(__file__).resolve().parent / "output"


# Load ticket data
tickets = pd.read_csv(OUTPUT_DIR / "capstone_tickets.csv")
tickets["created_at"] = pd.to_datetime(tickets["created_at"], utc=True)

closed_tickets = tickets.loc[tickets["status"] == "closed"].copy()
closed_tickets["resolved_at"] = pd.to_datetime(
    closed_tickets["resolved_at"], utc=True
)
elapsed = closed_tickets["resolved_at"] - closed_tickets["created_at"]
closed_tickets["resolution_hours"] = elapsed.dt.total_seconds() / 3600


# Calculate the summaries and compare counts with the data quality report
weekly_counts = tickets.groupby(
    pd.Grouper(key="created_at", freq="W-MON", label="left", closed="left")
).size()

category_counts = tickets.groupby("category").size().sort_values(ascending=False)

resolution_by_category = closed_tickets.groupby("category")["resolution_hours"]
resolution_summary = pd.DataFrame({
    "median_hours": resolution_by_category.median(),
    "p90_hours": resolution_by_category.quantile(0.90),
})

quality = pd.read_csv(OUTPUT_DIR / "data_quality.csv").set_index("check")
expected_total = int(quality.at["row_count", "measured_value"])
expected_closed = int(quality.at["closed_ticket_count", "measured_value"])

if len(tickets) != expected_total or weekly_counts.sum() != expected_total:
    raise SystemExit("The export or weekly totals do not match data_quality.csv.")
if category_counts.sum() != expected_total:
    raise SystemExit("The category totals do not match data_quality.csv.")
if len(closed_tickets) != expected_closed:
    raise SystemExit("The closed-ticket count does not match data_quality.csv.")

print(f"Row counts match data_quality.csv: {expected_total:,} total tickets, "
      f"{expected_closed:,} closed.")


# Write the three summary CSVs
weekly_counts.to_csv(
    OUTPUT_DIR / "weekly_volume.csv",
    index_label="week_start_utc",
    header=["incident_count"],
)

category_counts.to_csv(
    OUTPUT_DIR / "category_counts.csv",
    index_label="category",
    header=["incident_count"],
)

resolution_summary.to_csv(
    OUTPUT_DIR / "resolution_by_category.csv",
    index_label="category",
)


# Generate the three charts
fig, ax = plt.subplots()
ax.plot(weekly_counts.index, weekly_counts.values, marker="o")
ax.set_title("Weekly Ticket Volume")
ax.set_xlabel("Week starting Monday (UTC)")
ax.set_ylabel("Tickets per week")
fig.autofmt_xdate()
fig.savefig(OUTPUT_DIR / "weekly_volume.png")
plt.close(fig)

fig, ax = plt.subplots()
ax.barh(category_counts.index, category_counts.values)
ax.invert_yaxis()
ax.set_title("Ticket Counts by Category")
ax.set_xlabel("Number of tickets")
ax.set_ylabel("Ticket category")
fig.savefig(OUTPUT_DIR / "category_counts.png", bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots()
ax.hist(closed_tickets["resolution_hours"], bins=30)
ax.set_title("How Long Tickets Took to Resolve")
ax.set_xlabel("Resolution time (hours)")
ax.set_ylabel("Number of closed tickets")
fig.savefig(OUTPUT_DIR / "resolution_distribution.png")
plt.close(fig)


# Compare network and login/access resolution times
network_hours = closed_tickets.loc[
    closed_tickets["category"] == "network", "resolution_hours"
]
login_hours = closed_tickets.loc[
    closed_tickets["category"] == "logins and access", "resolution_hours"
]

result = mannwhitneyu(network_hours, login_hours, alternative="two-sided")
p_value = "< 0.001" if result.pvalue < 0.001 else f"= {result.pvalue:.3g}"
print(f"Mann–Whitney U = {result.statistic:,.1f}, p {p_value}")

(OUTPUT_DIR / "statistical_check.md").write_text(
    "# Resolution Time by Ticket Category\n\n"
    "I used a two-sided Mann–Whitney U test to compare resolution times "
    "for closed network and login/access tickets.\n\n"
    f"**Result:** U = {result.statistic:,.1f}, p {p_value}.\n\n"
    f"**Interpretation:** In this synthetic dataset, network tickets "
    f"generally took longer to resolve than login/access tickets "
    f"(median {network_hours.median():.2f} vs. "
    f"{login_hours.median():.2f} hours).\n",
    encoding="utf-8",
)


# Find the busiest weekday hour for the staffing report
staffing_start = pd.Timestamp("2026-10-19", tz="UTC")
staffing_end = pd.Timestamp("2026-11-16", tz="UTC")

recent_tickets = tickets.loc[
    (tickets["created_at"] >= staffing_start)
    & (tickets["created_at"] < staffing_end)
]
weekday_tickets = recent_tickets.loc[
    recent_tickets["created_at"].dt.day_of_week < 5
]

hourly_counts = (
    weekday_tickets.groupby(weekday_tickets["created_at"].dt.hour)
    .size()
    .reindex(range(24), fill_value=0)
)

# Divide by all 20 weekdays so days with zero arrivals at an hour count too.
average_arrivals = hourly_counts / 20

print(f"Tickets in the four-week window: {len(recent_tickets):,}")
print(f"Peak weekday hour: {average_arrivals.idxmax():02d}:00 UTC")
print(f"Average arrivals during peak hour: {average_arrivals.max():.2f}")
print(f"Analysis CSVs, PNGs, and statistical check saved to {OUTPUT_DIR}")