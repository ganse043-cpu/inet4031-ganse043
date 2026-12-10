import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu

tickets = pd.read_csv("capstone/data-science/output/capstone_tickets.csv")
tickets["created_at"] = pd.to_datetime(tickets["created_at"], utc=True)

print(tickets["created_at"].head(2))

weekly_counts = tickets.groupby(
    pd.Grouper(key="created_at", freq="W-MON", label="left", closed="left")
).size()

category_counts = tickets.groupby("category").size().sort_values(ascending=False)

print(weekly_counts.head())
print("Total tickets counted:", weekly_counts.sum())

weekly_counts.to_csv(
    "capstone/data-science/output/weekly_volume.csv",
    index_label="week_start_utc",
    header=["incident_count"],
)

print(tickets.columns)

category_counts.to_csv(
    "capstone/data-science/output/category_counts.csv",
    index_label="category",
    header=["incident_count"]
)

closed_tickets = tickets.loc[tickets["status"] == "closed"].copy()
print(len(closed_tickets))

closed_tickets["resolved_at"] = pd.to_datetime(
    closed_tickets["resolved_at"], utc=True
)

elapsed = closed_tickets["resolved_at"] - closed_tickets["created_at"]
closed_tickets["resolution_hours"] = elapsed.dt.total_seconds() / 3600

print(closed_tickets["resolution_hours"].head())

resolution_by_category = closed_tickets.groupby("category")["resolution_hours"]

print(resolution_by_category.median())
print(resolution_by_category.quantile(0.90))

resolution_summary = pd.DataFrame({
    "median_hours": resolution_by_category.median(),
    "p90_hours": resolution_by_category.quantile(0.90),
})

resolution_summary.to_csv(
    "capstone/data-science/output/resolution_by_category.csv",
    index_label="category"
)

fig, ax = plt.subplots()
ax.plot(weekly_counts.index, weekly_counts.values, marker="o")

ax.set_title("Weekly Ticket Volume")
ax.set_xlabel("Week starting Monday (UTC)")
ax.set_ylabel("Tickets per week")
fig.autofmt_xdate()

fig.savefig("capstone/data-science/output/weekly_volume.png")

fig, ax = plt.subplots()
ax.barh(category_counts.index, category_counts.values)
ax.invert_yaxis()

ax.set_title("Ticket Counts by Category")
ax.set_xlabel("Number of tickets")
ax.set_ylabel("Ticket category")

fig.savefig("capstone/data-science/output/category_counts.png", bbox_inches="tight")

fig, ax = plt.subplots()
ax.hist(closed_tickets["resolution_hours"], bins=30)

ax.set_title("How Long Tickets Took to Resolve")
ax.set_xlabel("Resolution time (hours)")
ax.set_ylabel("Number of Closed Tickets")

fig.savefig("capstone/data-science/output/resolution_distribution.png")

network_hours = closed_tickets.loc[
    closed_tickets["category"] == "network", "resolution_hours"
]
login_hours = closed_tickets.loc[
    closed_tickets["category"] == "logins and access", "resolution_hours"
]

result = mannwhitneyu(network_hours, login_hours, alternative="two-sided")
print(f"U = {result.statistic:,.1f}, p = {result.pvalue:.3g}")
p_value = "< 0.001" if result.pvalue < 0.001 else f"= {result.pvalue:.3g}"

with open(
    "capstone/data-science/output/statistical_check.md",
    "w",
    encoding="utf-8",
) as report:
    report.write(
        "# Resolution Time by Ticket Category\n\n"
        "I used a two-sided Mann–Whitney U test to compare resolution times "
        "for closed network and login/access tickets.\n\n"
        f"**Result:** U = {result.statistic:,.1f}, p {p_value}.\n\n"
        f"**Interpretation:** In this synthetic dataset, network tickets "
        f"generally took longer to resolve than login/access tickets "
        f"(median {network_hours.median():.2f} vs. "
        f"{login_hours.median():.2f} hours).\n"
    )