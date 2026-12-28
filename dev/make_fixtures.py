#!/usr/bin/env python3
"""Dev tool: fake data for building the desklet without Claude Code.

Times are relative to now, so re-run it to refresh them.

  python3 dev/make_fixtures.py live                    one account, "live" state
  python3 dev/make_fixtures.py critical --account work
  python3 dev/make_fixtures.py demo                    five accounts, one per account icon
  python3 dev/make_fixtures.py payload                 fake Claude Code status JSON on stdout
  python3 dev/make_fixtures.py payload --only five_hour   same, with the other window missing
  python3 dev/make_fixtures.py clear                   delete files this tool created

Scenarios: live, warning, critical, stale, reset, partial, waiting, broken, invalid
  partial: the 7-day window stopped arriving two days ago, the 5-hour one is current
  waiting: valid input is arriving but carries no usage limits (yet)
  broken:  last good data is 2 hours old and the latest input was not valid JSON
  invalid: the bridge runs but has never received valid input
Generated state files carry "fixture": true, so they never overwrite or delete
real bridge data (unless you pass --force to overwrite).
"""

import argparse
import json
import os
import sys
import time

UUID = "claude-usage@Anegm-exe"
H = 3600
D = 86400

# seen = seconds ago the bridge last ran.
# valid = seconds ago the input was last valid JSON (omitted: same as seen, None: never).
# five / seven = (used %, seconds until reset, seconds since that window last updated)
SCENARIOS = {
    "live": {"seen": 20, "five": (45, 2 * H + 600, 20), "seven": (28, 3 * D + 4 * H, 20)},
    "warning": {"seen": 30, "five": (82, H + 300, 30), "seven": (64, 2 * D, 30)},
    "critical": {"seen": 15, "five": (97, 1500, 15), "seven": (91, D + 6 * H, 15)},
    "stale": {"seen": 3 * H, "five": (60, H, 3 * H), "seven": (40, 2 * D, 3 * H)},
    "reset": {"seen": 6 * H, "five": (88, -H, 6 * H), "seven": (55, D, 6 * H)},
    "partial": {"seen": 20, "five": (45, 2 * H + 600, 20), "seven": (28, 3 * D + 4 * H, 2 * D)},
    "waiting": {"seen": 5, "five": None, "seven": None},
    "broken": {"seen": 5, "valid": 2 * H, "five": (60, H, 2 * H), "seven": (40, 2 * D, 2 * H)},
    "invalid": {"seen": 5, "valid": None, "five": None, "seven": None},
}

# One account per account icon; together they show all three statuses.
DEMO = {
    "default": "live",      # active
    "work": "warning",      # active, high usage
    "coffee": "critical",   # active, nearly used up
    "laptop": "stale",      # idle
    "misc": "broken",       # problem
}


def state_dir():
    base = os.environ.get("XDG_STATE_HOME") or os.path.join(
        os.path.expanduser("~"), ".local", "state"
    )
    return os.path.join(base, UUID)


def window(spec, now):
    if spec is None:
        return None
    percent, seconds, updated_ago = spec
    return {
        "used_percentage": float(percent),
        "resets_at": int(now + seconds),
        "updated_at": int(now - updated_ago),
    }


def build_state(account, scenario, now):
    s = SCENARIOS[scenario]
    valid = s["valid"] if "valid" in s else s["seen"]
    return {
        "schema": 1,
        "account": account,
        "seen_at": int(now - s["seen"]),
        "valid_payload_at": None if valid is None else int(now - valid),
        "five_hour": window(s["five"], now),
        "seven_day": window(s["seven"], now),
        "source": "statusline",
        "fixture": True,
    }


def read_json(path):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def write_fixture(directory, account, scenario, now, force):
    path = os.path.join(directory, account + ".json")
    existing = read_json(path)
    if isinstance(existing, dict) and not existing.get("fixture") and not force:
        print("skip %s: real data present (use --force to overwrite)" % path)
        return
    os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(build_state(account, scenario, now), handle, indent=2)
        handle.write("\n")
    print("wrote %s (%s)" % (path, scenario))


def clear(directory):
    if not os.path.isdir(directory):
        return
    for name in sorted(os.listdir(directory)):
        path = os.path.join(directory, name)
        data = read_json(path) if name.endswith(".json") else None
        if isinstance(data, dict) and data.get("fixture"):
            os.remove(path)
            print("removed %s" % path)


def payload(now, only=None):
    """Fake Claude Code status JSON. Claude Code sends no updated_at."""
    windows = {
        "five_hour": SCENARIOS["live"]["five"],
        "seven_day": SCENARIOS["live"]["seven"],
    }
    limits = {}
    for key, (percent, seconds, _ago) in windows.items():
        if only is None or only == key:
            limits[key] = {"used_percentage": float(percent), "resets_at": int(now + seconds)}
    print(json.dumps({"model": {"display_name": "Fake model"}, "rate_limits": limits}))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", help="a scenario name, demo, payload, or clear")
    parser.add_argument("--account", default="personal")
    parser.add_argument("--state-dir")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--only", choices=("five_hour", "seven_day"), help="payload: send only this window")
    args = parser.parse_args()

    directory = args.state_dir or state_dir()
    now = time.time()

    if args.what == "payload":
        payload(now, args.only)
    elif args.what == "clear":
        clear(directory)
    elif args.what == "demo":
        clear(directory)    # drop earlier fixtures so only the demo accounts remain
        for account, scenario in DEMO.items():
            write_fixture(directory, account, scenario, now, args.force)
    elif args.what in SCENARIOS:
        write_fixture(directory, args.account, args.what, now, args.force)
    else:
        sys.exit("unknown scenario: %s" % args.what)


if __name__ == "__main__":
    main()