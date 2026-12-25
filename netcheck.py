#!/usr/bin/env python3
"""Check DNS resolution and TCP connectivity, and log results to SQLite."""
import argparse
import socket
import sqlite3
import time
from datetime import datetime, timezone


def check(host, port, timeout=3.0):
    """Return (status, latency_ms, detail) for one host and port."""
    try:
        socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except (socket.gaierror, UnicodeError) as e:
        return "DNS_FAIL", None, str(e)
    start = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            latency = (time.perf_counter() - start) * 1000
            return "OK", round(latency, 1), ""
    except OSError as e:
        return "TCP_FAIL", None, str(e)


def save(db_path, host, port, result):
    con = sqlite3.connect(db_path)
    with con:
        con.execute(
            "CREATE TABLE IF NOT EXISTS checks "
            "(at TEXT, host TEXT, port INTEGER, status TEXT, latency_ms REAL, detail TEXT)"
        )
        con.execute(
            "INSERT INTO checks VALUES (?, ?, ?, ?, ?, ?)",
            (datetime.now(timezone.utc).isoformat(), host, port, *result),
        )
    con.close()


def parse_target(text):
    host, sep, port = text.rpartition(":")
    if not sep or not host or not port.isdigit() or not 0 < int(port) < 65536:
        raise argparse.ArgumentTypeError(f"expected host:port, got {text!r}")
    return host, int(port)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("targets", nargs="+", type=parse_target, help="host:port")
    parser.add_argument("--db", default="netcheck.db")
    args = parser.parse_args(argv)
    failed = False
    for host, port in args.targets:
        result = check(host, port)
        save(args.db, host, port, result)
        status, latency, detail = result
        info = f"{latency} ms" if latency is not None else detail
        print(f"{host}:{port}  {status}  {info}")
        failed = failed or status != "OK"
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
