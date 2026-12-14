import re
import argparse
from datetime import datetime, timedelta

pattern = r"^(\S+) .*?(Failed|Accepted) password for (?:invalid user )?(\S+) from (\S+) port (\d+)"


def parse_line(line):
    m = re.search(pattern, line)
    if m is None:
        return None
    return {
        "timestamp": datetime.fromisoformat(m.group(1)),
        "result": m.group(2),
        "user": m.group(3),
        "ip": m.group(4),
        "port": m.group(5),
    }


def group_failure_times(events):
    times = {}
    for event in events:
        if event["result"] == "Failed":
            ip = event["ip"]
            if ip not in times:
                times[ip] = []
            times[ip].append(event["timestamp"])
    return times


def has_burst(times, threshold, window):
    for i in range(len(times) - threshold + 1):
        group = times[i : i + threshold]
        if group[-1] - group[0] <= window:
            return True
    return False


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--log-file", required=True)
    cli.add_argument("--threshold", type=int, default=3)
    cli.add_argument("--window", type=int, default=5)
    args = cli.parse_args()
    events = []
    try:
        with open(args.log_file) as f:
            for line in f:
                event = parse_line(line)
                if event is not None:
                    events.append(event)
    except FileNotFoundError:
        cli.error(f"log file not found: {args.log_file}")
    except PermissionError:
        cli.error(f"cannot read log file (check permissions or that it is not a directory): {args.log_file}")

    print(f"Parsed {len(events)} authentication events")

    window = timedelta(minutes=args.window)
    alerts = 0

    for ip, times in group_failure_times(events).items():
        if has_burst(sorted(times), args.threshold, window):
            print(f"ALERT: {ip} had {args.threshold}+ failed logins within {args.window} minutes")
            alerts += 1

    if alerts == 0:
        print("No bursts detected")
