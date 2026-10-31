#!/usr/bin/env bash
set -e
mkdir -p logs
cat > notes.md <<'P'
Team notes: the database is probably slow this week. Maybe add an index.
P
python3 - <<'P'
lines = ["01:00:00 report start", "01:00:02 db query orders 1.2s", "01:00:03 db query customers 0.8s"]
minute = 0
for i in range(8):
    lines.append(f"01:{minute:02d}:30 exchange-rate call attempt {i + 1} timed out after 300s, retrying")
    minute += 5
lines += ["01:40:31 exchange-rate call ok", "01:40:33 db query totals 1.1s", "01:40:35 report done"]
open("logs/report.log", "w").write("\n".join(lines) + "\n")
P
