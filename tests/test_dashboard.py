import csv
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript((PROJECT / "prepare.sql").read_text())

    def test_sla_boundaries(self):
        rows = [
            (1, "2026-11-01 00:00:00", None, 4),
            (2, "2026-11-01 00:00:00", "2026-11-01 04:00:00", 4),
            (3, "2026-11-01 00:00:00", "2026-11-01 04:00:01", 4),
        ]
        self.db.executemany("INSERT INTO raw_tickets VALUES (?, 'A', 'B', 'High', ?, ?, ?)", rows)
        self.assertEqual(
            self.db.execute("SELECT sla_outcome FROM prepared_tickets ORDER BY ticket_id").fetchall(),
            [("Open",), ("Met",), ("Breached",)],
        )

    def test_invalid_data(self):
        for opened, resolved, sla in [
            ("bad", None, 4),
            ("2026-02-30 00:00:00", None, 4),
            ("2026-11-01 00:00:00", "bad", 4),
            ("2026-11-01 00:00:00", "2026-10-31 23:00:00", 4),
            ("2026-11-01 00:00:00", None, 0),
            ("2026-11-01 00:00:00", None, 1.5),
        ]:
            with self.subTest(opened=opened, resolved=resolved, sla=sla):
                with self.assertRaises(sqlite3.IntegrityError):
                    self.db.execute("INSERT INTO raw_tickets VALUES (1, 'A', 'B', 'High', ?, ?, ?)", (opened, resolved, sla))

    def test_demo_baseline(self):
        with (PROJECT / "tickets.csv").open(newline="") as source:
            rows = [row[:5] + [row[5] or None, row[6]] for row in list(csv.reader(source))[1:]]
        self.db.executemany("INSERT INTO raw_tickets VALUES (?, ?, ?, ?, ?, ?, ?)", rows)
        actual = self.db.execute("""
            SELECT COUNT(*), COUNT(resolution_hours), ROUND(AVG(resolution_hours), 1),
                   SUM(sla_outcome = 'Met'), SUM(issue = 'Password reset')
            FROM prepared_tickets
        """).fetchone()
        self.assertEqual(actual, (120, 96, 17.0, 56, 20))

    def test_html_is_current(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder)
            for name in ("build_dashboard.py", "prepare.sql", "tickets.csv", "dashboard-template.html"):
                (copy / name).write_bytes((PROJECT / name).read_bytes())
            subprocess.run([sys.executable, str(copy / "build_dashboard.py")], check=True, capture_output=True)
            self.assertEqual((copy / "Dashboard.html").read_bytes(), (PROJECT / "Dashboard.html").read_bytes())
