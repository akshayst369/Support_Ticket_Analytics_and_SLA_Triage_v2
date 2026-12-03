CREATE TABLE raw_tickets (
    ticket_id INTEGER PRIMARY KEY, category TEXT NOT NULL, issue TEXT NOT NULL,
    priority TEXT NOT NULL,
    opened_at TEXT NOT NULL CHECK (
        datetime(opened_at, '+0 seconds') IS opened_at
        AND substr(opened_at, 1, 4) <> '0000'
    ),
    resolved_at TEXT CHECK (
        resolved_at IS NULL OR (
            datetime(resolved_at, '+0 seconds') IS resolved_at
            AND resolved_at >= opened_at
        )
    ),
    sla_hours INTEGER NOT NULL CHECK (typeof(sla_hours) = 'integer' AND sla_hours > 0)
);

CREATE VIEW prepared_tickets AS
WITH durations AS (
    SELECT *, (CAST(strftime('%s', resolved_at) AS INTEGER) - CAST(strftime('%s', opened_at) AS INTEGER)) / 3600.0 AS resolution_hours
    FROM raw_tickets
)
SELECT *, CASE
    WHEN resolved_at IS NULL THEN 'Open'
    WHEN resolution_hours <= sla_hours THEN 'Met'
    ELSE 'Breached'
END AS sla_outcome
FROM durations;
