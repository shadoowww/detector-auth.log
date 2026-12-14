from datetime import datetime, timedelta
from log_parser import has_burst
from log_parser import parse_line


def test_failed_password_invalid_user():
    line = (
        "2026-01-01T10:00:00-03:00 host sshd-session[100]: "
        "Failed password for invalid user admin from 203.0.113.5 port 40000 ssh2"
    )

    event = parse_line(line)

    assert event["result"] == "Failed"
    assert event["user"] == "admin"
    assert event["ip"] == "203.0.113.5"


def test_has_burst_finds_cluster_in_the_middle():
    times = [
        datetime(2026, 1, 1, 10, 0),
        datetime(2026, 1, 1, 10, 20),
        datetime(2026, 1, 1, 10, 21),
        datetime(2026, 1, 1, 10, 23),
        datetime(2026, 1, 1, 11, 0),
    ]

    result = has_burst(times, 3, timedelta(minutes=5))

    assert result is True
