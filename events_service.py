from collections import deque
import json
import time
from db import init_db, log_event
import paho.mqtt.client as mqtt


class ZoneTracker:

  def __init__(self, smoothing_sec: int, away_sec: int, owner: str | None):
    self.smoothing_sec = smoothing_sec
    self.away_sec = away_sec
    self.owner = owner
    self.samples = deque()
    self.away_start: float | None = None
    self.flagged = False

  def update(self, present: bool, now: float) -> dict | None:
    self.samples.append((now, present))
    while self.samples and (now - self.samples[0][0]) > self.smoothing_sec:
      self.samples.popleft()

    smooth_present = sum(1 for _, p in self.samples if p) >= (
        len(self.samples) / 2
    )

    if smooth_present:
      self.away_start = None
      self.flagged = False
      return None

    if self.away_start is None:
      self.away_start = now
    elif (now - self.away_start) >= self.away_sec and not self.flagged:
      self.flagged = True
      mins = int((now - self.away_start) // 60)
      return {
          "start_ts": self.away_start,
          "end_ts": now,
          "details": f"{self.owner or 'Unknown'} away for {mins} min",
      }

    return None


def main() -> None:
  with open("config.json", "r", encoding="utf-8") as f:
    cfg = json.load(f)

  db_conn = init_db()
  trackers = {
      zone: ZoneTracker(
          cfg["smoothing_sec"], cfg["away_threshold_sec"], owner
      )
      for zone, owner in cfg["desk_owners"].items()
  }

  def on_connect(client, userdata, flags, reason_code, properties=None):
    print("MQTT connected:", reason_code)
    client.subscribe(cfg["mqtt"]["topic"])

  def on_message(client, userdata, msg):
    data = json.loads(msg.payload.decode("utf-8")).get("after", {})
    if data.get("label") != "person":
      return

    now = time.time()
    active_zones = set(data.get("entered_zones", []))

    for zone, tracker in trackers.items():
      flag = tracker.update(zone in active_zones, now)
      if flag:
        log_event(
            db_conn,
            staff_name=tracker.owner,
            zone_id=zone,
            event_type="away",
            start_ts=flag["start_ts"],
            end_ts=flag["end_ts"],
            details=flag["details"],
        )
        print("SAVED:", flag["details"])

  client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
  client.on_connect = on_connect
  client.on_message = on_message
  client.connect(cfg["mqtt"]["host"], cfg["mqtt"]["port"], keepalive=60)
  client.loop_forever()


if __name__ == "__main__":
  main()