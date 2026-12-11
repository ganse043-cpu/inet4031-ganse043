# Harborlight Logistics Support Desk Staffing Report

Prepared for Dana Okafor and Priya Nair

## What the analysis showed

- **Weekly ticket volume rose from 600 to 900** over 16 weeks. This increase was built into the synthetic dataset. [Weekly ticket volume](output/weekly_volume.png)
- **Dispatch app tickets were the most common**, with 2,449 tickets, followed by scanners and handhelds with 2,437. [Ticket counts by category](output/category_counts.png)
- **Network tickets took the longest to resolve.** Half of closed network tickets were resolved within 18.63 hours, and 90% were resolved within 57.53 hours. For login and access tickets, those figures were 2.82 and 9.10 hours. The statistical comparison supported the difference in the simulation (Mann–Whitney U = 5,140,907.5, p < 0.001). [Resolution-time distribution](output/resolution_distribution.png)

## Staffing estimate

I averaged arrivals for each weekday hour across the last four complete weeks, from October 19 through November 15, 2026. The busiest hour was **11:00 a.m. to noon UTC**, with an average of **14.55 new tickets** across 20 weekdays.

I assumed each ticket takes **15 minutes of active work** and each agent spends **75% of the hour** on tickets. To estimate the number of agents needed, I multiplied arrivals per hour by 0.25 hours of work per ticket, divided by 0.75, and rounded up.

| Scenario | Average arrivals per hour | Calculation | Agents needed |
|---|---:|---|---:|
| Current simulated volume | 14.55 | 14.55 × 0.25 ÷ 0.75 = 4.85 | 5 |
| 20% more arrivals | 17.46 | 17.46 × 0.25 ÷ 0.75 = 5.82 | 6 |

The ticket data is synthetic, and the 15-minute handling time is an assumption. Measured resolution time includes waiting for responses or escalation. This estimate uses average arrivals, so actual coverage needs could vary with short spikes, absences, and overlapping shifts.

## Recommendation

Keep the **six-agent team**. Schedule **five agents on ticket duty from 11:00 a.m. to noon UTC on weekdays** at the modeled volume. Plan for **all six on ticket duty during that hour** if arrivals increase by 20%. Make sure the shift has dispatch app coverage and a clear path to escalate network incidents. Before changing schedules or making a hiring decision, verify peak arrivals and active handling times using real support desk records.