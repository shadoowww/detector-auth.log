import re
import argparse
from datetime import datetime

patron = r"^(\S+) .*?(Failed|Accepted) password for (?:invalid user )?(\S+) from (\S+) port (\d+)"

def parsear_linea(linea):
    m = re.search(patron, linea)
    if m is None:
        return None
    return {
        "fecha": datetime.fromisoformat(m.group(1)),
        "resultado": m.group(2),
        "usuario": m.group(3),
        "ip": m.group(4),
        "puerto": m.group(5),
    }

def count_failures(events):
    counts = {}
    for event in events:
        if event["resultado"] == "Failed":
            ip = event["ip"]
            counts[ip] = counts.get(ip, 0) + 1
    return counts

def find_suspects(counts, threshold):
    suspects = {}
    for ip, amount in counts.items():
        if amount >= threshold:
            suspects[ip] = amount
    return suspects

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
    args = cli.parse_args()
    eventos = []
    try:
        with open(args.log_file) as f:
            for linea in f:
                evento = parsear_linea(linea)
                if evento is not None:
                    eventos.append(evento)
    except FileNotFoundError:
        cli.error(f"log file not found: {args.log_file}")

    print("Eventos:", len(eventos))
    for e in eventos:
        print(e)

    counts = count_failures(eventos)
    suspects = find_suspects(counts, args.threshold)

    for ip, amount in suspects.items():
        print(f"ALERT: {ip} had {amount} failed logins")


