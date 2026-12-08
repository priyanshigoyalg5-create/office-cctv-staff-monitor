import json
from events_service import ZoneTracker

with open("config.json", "r", encoding="utf-8") as f:
  cfg = json.load(f)

trackers = {
    zone: ZoneTracker(
        cfg["smoothing_sec"], cfg["away_threshold_sec"], owner
    )
    for zone, owner in cfg["desk_owners"].items()
}

t = 1000.0

# 1. Start mein teeno apni seat par hain
assert trackers["desk_1"].update(True, t) is None
assert trackers["desk_2"].update(True, t) is None
assert trackers["desk_3"].update(True, t) is None

# 2. Samrat aur Rakhi seat se uthe (away_start = 1600); Aarti baithi hai
t += 600
assert trackers["desk_1"].update(False, t) is None
assert trackers["desk_2"].update(True, t) is None
assert trackers["desk_3"].update(False, t) is None

# 3. 20 min (1200s) aur beet gaye -> FLAG aana chahiye
t += 1200
flag_samrat = trackers["desk_1"].update(False, t)
flag_aarti = trackers["desk_2"].update(True, t)
flag_rakhi = trackers["desk_3"].update(False, t)

print(flag_samrat)
print(flag_rakhi)

assert flag_samrat == "FLAG: Samrat away for 20 min"
assert flag_aarti is None
assert flag_rakhi == "FLAG: Rakhi away for 20 min"

# 4. Samrat wapas seat par aaya -> reset hona chahiye
t += 60
assert trackers["desk_1"].update(True, t) is None
assert trackers["desk_1"].away_start is None
assert trackers["desk_1"].flagged is False

print("Test passed!")