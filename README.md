# Port-Scanner

A beginner-friendly Python port scanner for Kali Linux and Termux, with an interactive menu and a command line mode.

> **Legal:** Scan only systems you own or have written permission to test. Unauthorized scanning may be illegal.<br>
> by Zeeshan ALi

## Contents
[Features](#features) | [Requirements](#requirements) | [Installation](#installation) | [Quick start](#quick-start) | [Command line](#command-line) | [Results](#understanding-results) | [Settings](#settings-and-themes) | [Update](#updating) | [Troubleshooting](#troubleshooting)

## Features
| Feature | Description |
|---|---|
| TCP scan | Fast asyncio connect scan |
| UDP scan | Threaded UDP probes |
| SYN scan | Half-open scan with scapy (root required) |
| Host discovery | Finds live hosts in a network (/22 or smaller) |
| Banner grabbing | Shows the software answering on a port |
| Reports | Save as TXT, JSON or CSV |
| Rate limit | Delay between probes |
| Themes | hacker, ocean, sunset, mono |
| Random banners | A new look on each run |
| Auto setup | Installs missing packages, tries 3 mirrors |
| Self-update | Updates from GitHub |

## Requirements
- Python 3.8 or newer, with pip
- Internet for the first run (to install packages)
- Packages: `rich`, `pyfiglet`, `scapy` (installed automatically)

## Installation

### Kali / Debian / Ubuntu
```bash
sudo apt update && sudo apt install -y python3 python3-pip git
git clone https://github.com/Zeeshan-78/Port-Scanner.git
cd Port-Scanner
python3 portscanner.py
```

### Termux (Android)
```bash
pkg update && pkg install -y python git
git clone https://github.com/Zeeshan-78/Port-Scanner.git
cd Port-Scanner
python portscanner.py
```

If automatic setup fails, install manually:
```bash
python3 -m pip install -r requirements.txt
```

## Quick start
1. Run `python3 portscanner.py`.
2. Choose `1` for a TCP scan.
3. Enter `127.0.0.1` as the target.
4. Press Enter to scan ports `1-1024`.
5. Enter a file name such as `report.txt`, or press Enter to skip.

### Menu
| Option | Action |
|---|---|
| 1 | TCP scan |
| 2 | UDP scan |
| 3 | SYN scan |
| 4 | Host discovery |
| 5 | Settings |
| 6 | Check for update |
| 0 | Exit |

## Command line
```bash
python3 portscanner.py -t 127.0.0.1 -p 1-1000
python3 portscanner.py -t 127.0.0.1 -p 22,80,443 -o report.json
python3 portscanner.py -t 127.0.0.1 -p 53,123 -m udp
sudo python3 portscanner.py -t 192.168.1.10 -p 22,80 -m syn
python3 portscanner.py -t 192.168.1.0/24 -m discover
python3 portscanner.py -t 192.168.1.10 --threads 50 --timeout 2 --delay 0.1
```

| Option | Meaning | Default |
|---|---|---|
| `-t`, `--target` | IP, domain, or network for discovery | menu |
| `-p`, `--ports` | `80`, `22,80` or `1-1000` | `1-1024` |
| `-m`, `--mode` | `tcp`, `udp`, `syn`, `discover` | `tcp` |
| `--threads` | Parallel probes (max 500) | 100 |
| `--timeout` | Seconds to wait | 1.0 |
| `--delay` | Seconds between probes | 0 |
| `--no-banner` | Skip banner grabbing | off |
| `-o`, `--output` | `.txt`, `.json` or `.csv` report | none |
| `--update` | Update the tool | |

## Understanding results
| State | Meaning |
|---|---|
| open | A service accepted the connection or replied |
| closed | The port refused (hidden from the table, but counted) |
| filtered | No clear answer, often a firewall |
| open\|filtered | UDP gave no reply, so it cannot be decided |
| up | Host answered during discovery |

Example row from a local test server:
```
8000 | open | unknown | Server: SimpleHTTP/0.6 Python/3.12.3
```

The service name is a guess from the port number. The banner is what the server actually sent.

## Settings and themes
Choose menu option `5` to change theme, threads, timeout, delay and the startup update check. They are saved in `settings.json`.

## Updating
Use menu option `6` or `python3 portscanner.py --update`. Old files are kept as `.bak`.

## Troubleshooting
| Problem | Fix |
|---|---|
| SYN scan needs root | Run with `sudo` |
| `No module named pip` | Install `python3-pip` |
| Many filtered ports | Raise `--timeout`, lower `--threads` |
| Discovery misses a host | Its firewall may drop the probes |
| Update fails | Check internet and that the repository is public |

## Limitations
IPv4 only. No HTTPS banners. SYN scan is slow on large ranges, unreliable on `127.0.0.1`, and usually unavailable on Termux without root.

## Project structure
```
portscanner.py   CLI and menu
deps.py          Dependency check and install
banners.py       Random banners
scanner.py       Scan engines and reports
config.py        Settings and themes
updater.py       Self-update
docs/            PDF guide
```

## Documentation
Read the [full guide](docs/Port-Scanner-Guide.pdf).

## License
[MIT](LICENSE)
