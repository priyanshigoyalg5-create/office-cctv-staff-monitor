import json
from db import init_db, log_event
from events_service import ZoneTracker

with open("config.json", "r", encoding="utf-8") as f:
  cfg = json.load(f)

conn = init_db(":memory:")  # test ke liye temporary in-memory DB
trackers = {
    zone: ZoneTracker(
        cfg["smoothing_sec"], cfg["away_threshold_sec"], owner
    )
    for zone, owner in cfg["desk_owners"].items()
}

t = 1000.0
assert trackers["desk_1"].update(True, t) is None

t += 600
assert trackers["desk_1"].update(False, t) is None

t += 1200
flag = trackers["desk_1"].update(False, t)
assert flag is not None

log_event(
    conn,
    staff_name=trackers["desk_1"].owner,
    zone_id="desk_1",
    event_type="away",
    start_ts=flag["start_ts"],
    end_ts=flag["end_ts"],
    details=flag["details"],
)

rows = conn.execute(
    "SELECT staff_name, zone_id, event_type, details FROM events"
).fetchall()
print("DB Rows:", rows)
assert len(rows) == 1
assert rows[0][0] == "Samrat"
assert rows[0][2] == "away"
print("DB test passed!")