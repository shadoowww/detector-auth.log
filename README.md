# Auth Log Detector

A small Python tool that reads SSH authentication events from a Linux `auth.log`
(or `journalctl`) and flags brute-force bursts: an IP address failing several
logins within a short time window.

## Problem

SSH servers get probed constantly. A single failed login is normal noise (a
typo, a forgotten password); what matters for detection is a **cluster** of
failures from the same source in a short time. This tool parses the log,
groups failures by source IP, and alerts when a configurable number of
failures happen inside a configurable time window.

## Threat model

**Detects:**
- Brute-force / credential-stuffing bursts from a single IP against SSH,
  using a sliding time window (not just a raw failure count).

**Does not detect (known gaps):**
- Distributed attacks spread across many IPs (each IP alone stays under the
  threshold).
- Attacks from a shared IP, such as an office behind NAT (legitimate traffic
  from many users looks like one noisy source).
- Password spraying (one password against many usernames) or "success after
  failures" (a login that follows a burst) — these were planned but are not
  implemented yet.
- Log rotation (`auth.log.1`, `.gz`) — only a single, uncompressed file is
  read.
- Non-ISO timestamps. The parser expects an ISO 8601 date
  (`2026-01-01T10:00:00-03:00`, as produced by `journalctl -o short-iso` on
  recent Debian/Kali systems). Classic syslog-style logs
  (`Nov 13 11:50:38`, as on many Ubuntu/Debian or RHEL/CentOS installs) are
  **not** parsed correctly yet.

## Usage

```bash
python log_parser.py --log-file /path/to/auth.log --threshold 3 --window 5
```

| Option | Meaning | Default |
|---|---|---|
| `--log-file` | Path to the log file (required) | — |
| `--threshold` | Minimum failures from one IP to raise an alert | `3` |
| `--window` | Time window, in minutes, those failures must fall within | `5` |

Example output:

```
Parsed 6 authentication events
ALERT: 192.168.56.xxx had 3+ failed logins within 5 minutes
```

If no burst is found, it prints `No bursts detected` instead.

### Where the log lives

- Recent Kali: no `/var/log/auth.log` by default; use
  `journalctl -u ssh -o short-iso > auth.log` to get a compatible file.
- Debian/Ubuntu: `/var/log/auth.log`.
- RHEL/Fedora: `/var/log/secure` (not yet tested against this parser).

Reading the log only needs membership in the `systemd-journal` group (or
read access to the log file); root is not required.

## How it was measured

Tested in an isolated lab: two VirtualBox VMs (Kali as attacker, Ubuntu as
victim) on a host-only network, so the "attack" never reaches the real
network or the internet.

- **Attack:** Hydra against a nonexistent user, 6 password attempts, all
  failing within 7 seconds. With the default settings
  (`--threshold 3 --window 5`), the tool alerted correctly.
- **Normal traffic:** one mistyped password followed by a correct login (a
  single, isolated failure). No alert was raised — this is the expected
  behavior, since a lone typo is not a burst.
- **Threshold sweep on the same attack log:** `--threshold 6` still caught
  it; `--threshold 7` missed it completely, because the attack had exactly 6
  failures. This shows the core trade-off of this kind of detector: a higher
  threshold means fewer false positives but lets a disciplined attacker
  (fewer attempts than the threshold) go unnoticed.

Sample logs from this lab run are in [`sample/lab-attack.log`](sample/lab-attack.log)
and [`sample/lab-normal-traffic.log`](sample/lab-normal-traffic.log), with the
source IP's last octet masked.

## Why not just use fail2ban?

This project isn't meant to replace fail2ban or similar tools in production.
It exists to show, end to end, how this kind of detection actually works —
parsing, grouping, sliding-window logic — and to measure it against a real
attack and real traffic instead of only trusting it by assumption.

## Project layout

```
log_parser.py              # parser + detection logic + CLI
tests/test_log_parser.py   # pytest unit tests
sample/auth.log            # small synthetic sample
sample/lab-attack.log       # real Hydra attack from the lab
sample/lab-normal-traffic.log  # real normal SSH traffic from the lab
```

## Requirements

Python 3.9+, standard library only for the core logic. `pytest` is only
needed to run the tests (`pip install pytest`, see `.venv` setup below).

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1   # Windows PowerShell
python -m pip install pytest
python -m pytest -v
```
