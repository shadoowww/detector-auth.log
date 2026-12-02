from log_parser import parsear_linea


def test_failed_password_invalid_user():
    line = (
        "2026-01-01T10:00:00-03:00 host sshd-session[100]: "
        "Failed password for invalid user admin from 203.0.113.5 port 40000 ssh2"
    )

    event = parsear_linea(line)

    assert event["resultado"] == "Failed"
    assert event["usuario"] == "admin"
    assert event["ip"] == "203.0.113.5"