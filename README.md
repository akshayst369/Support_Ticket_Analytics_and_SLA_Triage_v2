# Customer Support Ticket Analytics Dashboard

**Stack:** Python, SQLite, HTML, CSS, JavaScript.

Open **Dashboard.html** in Safari or Chrome. The demo runs offline and needs no installation. Use the Category and Priority filters to explore ticket volume, resolution rate, average resolution time, SLA outcomes, and recurring issues.

To rebuild after editing the sample data, run `python3 build_dashboard.py` from this folder using Python 3. The script loads `tickets.csv` into SQLite, uses `prepare.sql` to calculate ticket-level resolution hours and SLA outcomes, and embeds the results in the HTML. JavaScript recalculates the metrics for the current filters.

The sample uses elapsed hours. Resolved tickets at or below the priority-specific SLA target count as met. Open tickets are included in ticket volume and the outcome breakdown. Average resolution time and SLA compliance use resolved tickets only.

## Interview demo

1. Show the baseline of 120 tickets, 80.0% resolved, 17.0 hours average resolution, and 58.3% SLA compliance.
2. Filter by High priority and show which categories and issues appear.
3. Reset the filters and point out that password resets are the most frequent issue, at 20 tickets.

## SLA triage

The queue shows open tickets at the fixed demo snapshot of **27 November 2026, 10:00 UTC**, ordered by earliest SLA deadline. The deadline is the opening time plus the priority SLA target. Past deadlines are overdue. Deadlines from now through the next four hours are due soon. Category and Priority filter the queue and the analytics together.

At baseline the queue has 24 open tickets, including 22 overdue, one due soon and one on track. To demo a concrete action, select **Billing → High** and find **#118 Payment failed**, with four hours left. Check the recurring issues table for similar tickets, then clear the filters to return to the full queue.

Two synthetic open ticket timestamps were adjusted to demonstrate due-soon and on-track states. The historical KPI totals are unchanged.

## Investigate SLA breaches

Keep Category and Priority set to the group you want to investigate. In **Top recurring issues**, compare total ticket count, breach counts and rates among resolved tickets, and average resolution. Expand **Ticket Explorer** and choose **Breached** to compare each ticket’s actual resolution time with its SLA target. The explorer’s outcome filter applies only to its table, so the dashboard still shows the full category and priority context.

For an open ticket, time left or overdue is the difference between its SLA deadline and the fixed snapshot. For example, #1 opened on 1 November at 08:00 UTC. Its eight-hour SLA ended that day at 16:00 UTC, so it is 25 days and 18 hours overdue at the snapshot. The queue displays long gaps in days and hours.

Run `python3 -m unittest discover -s tests -v` to check SLA boundaries, invalid data rejection, baseline metrics and HTML build freshness. CSV timestamps use UTC in `YYYY-MM-DD HH:MM:SS` format.
