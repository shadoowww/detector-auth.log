import re
import argparse

patron = r"^(\S+) .*?(Failed|Accepted) password for (?:invalid user )?(\S+) from (\S+) port (\d+)"

def parsear_linea(linea):
    m = re.search(patron, linea)
    if m is None:
        return None
    return {
        "fecha": m.group(1),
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



if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--log-file", required=True)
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


