"""Self-update from GitHub (main branch)."""
import os
import urllib.request
from pathlib import Path

from rich.prompt import Confirm

RAW = "https://raw.githubusercontent.com/Zeeshan-78/Port-Scanner/main/"
FILES = ["portscanner.py", "deps.py", "banners.py", "scanner.py", "config.py",
         "updater.py", "requirements.txt", "version.txt"]
ROOT = Path(__file__).resolve().parent


def fetch(name, timeout=10):
    with urllib.request.urlopen(RAW + name, timeout=timeout) as r:
        return r.read()


def as_tuple(text):
    return tuple(int(x) for x in text.strip().split("."))


def local_version():
    try:
        return (ROOT / "version.txt").read_text().strip()
    except OSError:
        return "0"


def newer(timeout=10):
    remote = fetch("version.txt", timeout).decode().strip()
    return remote if as_tuple(remote) > as_tuple(local_version()) else None


def notify(console):
    try:
        v = newer(timeout=3)
        if v:
            console.print(f"New version {v} available (option 6).")
    except (OSError, ValueError):
        pass


def update(console):
    """Returns True when files were replaced."""
    try:
        v = newer()
        if not v:
            console.print(f"Already latest ({local_version()}).")
            return False
        if not Confirm.ask(f"Version {v} install karein?", default=True):
            return False
        data = {n: fetch(n) for n in FILES}  # download all before changing any
        for name, body in data.items():
            if name.endswith(".py"):
                compile(body, name, "exec")
        for name, body in data.items():
            target = ROOT / name
            if target.exists():
                (ROOT / (name + ".bak")).write_bytes(target.read_bytes())
            tmp = ROOT / (name + ".tmp")
            tmp.write_bytes(body)
            os.replace(tmp, target)
    except (OSError, ValueError, SyntaxError) as e:
        console.print(f"Update fail: {e}")
        return False
    console.print("Updated! Tool dobara chalayen.")
    return True
