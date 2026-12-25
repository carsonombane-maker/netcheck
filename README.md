# netcheck

A small command-line tool that shows whether a connection problem is DNS or TCP, and logs every check to SQLite.

## Install

Needs Python 3 and no extra packages.

```bash
git clone https://github.com/carsonombane-maker/netcheck.git
cd netcheck
```

## Run

```bash
python3 netcheck.py example.com:443 localhost:22
```

| Status | Meaning | Look at |
|---|---|---|
| OK | TCP connection opened | |
| DNS_FAIL | Name did not resolve | DNS settings, spelling |
| TCP_FAIL | Resolved, but could not connect | Service, firewall, routing |

## View history

```bash
python3 -c "import sqlite3; [print(r) for r in sqlite3.connect('netcheck.db').execute('SELECT * FROM checks')]"
```

## Test

```bash
python3 -m unittest
```

## Example output

A test server was listening on port 8765; nothing was listening on port 1.

```text
127.0.0.1:8765  OK  0.2 ms
localhost:1  TCP_FAIL  [Errno 111] Connection refused
nohost.invalid:80  DNS_FAIL  [Errno -2] Name or service not known
```

## Test results

```text
test_bad_target_rejected (test_netcheck.NetcheckTests.test_bad_target_rejected) ... ok
test_closed_port_fails (test_netcheck.NetcheckTests.test_closed_port_fails) ... ok
test_open_port_is_ok (test_netcheck.NetcheckTests.test_open_port_is_ok) ... ok
test_result_saved (test_netcheck.NetcheckTests.test_result_saved) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.006s

OK
```
