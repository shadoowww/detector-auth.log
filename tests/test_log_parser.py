from datetime import datetime, timedelta
from log_parser import has_burst
from log_parser import parsear_linea
from log_parser import count_failures
from log_parser import find_suspects

def test_failed_password_invalid_user():
    line = (
        "2026-01-01T10:00:00-03:00 host sshd-session[100]: "
        "Failed password for invalid user admin from 203.0.113.5 port 40000 ssh2"
    )

    event = parsear_linea(line)

    assert event["resultado"] == "Failed"
    assert event["usuario"] == "admin"
    assert event["ip"] == "203.0.113.5"

def test_count_failures_ignores_accepted():
    events = [
        {"resultado": "Failed", "ip": "203.0.113.5"},
        {"resultado": "Failed", "ip": "203.0.113.5"},
        {"resultado": "Accepted", "ip": "203.0.113.7"},
    ]

    counts = count_failures(events)

    assert counts == {"203.0.113.5": 2}

def test_find_suspects_includes_exact_threshold():
    counts = {"203.0.113.5": 3, "203.0.113.9": 2}

    suspects = find_suspects(counts, 3)

    assert suspects == {"203.0.113.5": 3}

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




















    