"""Build a standalone dashboard from the CSV using SQLite."""
import csv
import json
import sqlite3
from pathlib import Path

snapshot = "2026-11-27 10:00:00"
project = Path(__file__).resolve().parent
with (project / "tickets.csv").open(encoding="utf-8", newline="") as source:
    records = [
        (
            int(row["Ticket ID"]), row["Category"], row["Issue"], row["Priority"],
            row["Opened At"], row["Resolved At"] or None, int(row["SLA Hours"]),
        )
        for row in csv.DictReader(source)
    ]

with sqlite3.connect(":memory:") as database:
    database.row_factory = sqlite3.Row
    database.executescript((project / "prepare.sql").read_text(encoding="utf-8"))
    for record in records:
        try:
            database.execute("""
                INSERT INTO raw_tickets
                    (ticket_id, category, issue, priority, opened_at, resolved_at, sla_hours)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, record)
        except sqlite3.IntegrityError as error:
            raise SystemExit(f"Invalid ticket #{record[0]}: {error}") from error
    tickets = [
        dict(row)
        for row in database.execute("""
            SELECT ticket_id AS id, category, issue, priority, opened_at, sla_hours,
                   resolution_hours AS hours, sla_outcome AS outcome,
                   CASE WHEN resolved_at IS NULL THEN
                       (CAST(strftime('%s', opened_at) AS INTEGER) + sla_hours * 3600
                        - CAST(strftime('%s', ?) AS INTEGER))
                   END AS seconds_remaining
            FROM prepared_tickets
            ORDER BY ticket_id
        """, (snapshot,))
    ]

template = (project / "dashboard-template.html").read_text(encoding="utf-8")
payload = json.dumps(tickets, separators=(",", ":")).replace("<", "\\u003c")
(project / "Dashboard.html").write_text(
    template.replace("__SNAPSHOT__", snapshot[:16] + " UTC").replace("__TICKETS_JSON__", payload), encoding="utf-8"
)
print(f"Built Dashboard.html from {len(tickets)} tickets.")
