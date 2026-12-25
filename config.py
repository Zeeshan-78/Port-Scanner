"""Settings and themes, stored in settings.json next to the tool."""
import json
from pathlib import Path

from rich.prompt import Confirm, FloatPrompt, IntPrompt, Prompt

PATH = Path(__file__).with_name("settings.json")
THEMES = {
    "hacker": {"main": "green", "good": "bold bright_green", "warn": "yellow", "bad": "red"},
    "ocean": {"main": "cyan", "good": "bold bright_cyan", "warn": "blue", "bad": "red"},
    "sunset": {"main": "magenta", "good": "bold yellow", "warn": "bright_magenta", "bad": "bold red"},
    "mono": {"main": "default", "good": "bold", "warn": "dim", "bad": "bold underline"},
}
DEFAULTS = {"theme": "hacker", "threads": 100, "timeout": 1.0, "delay": 0.0,
            "check_updates": True}


def load():
    cfg = dict(DEFAULTS)
    try:
        saved = json.loads(PATH.read_text())
        cfg.update({k: v for k, v in saved.items()
                    if k in DEFAULTS and type(v) is type(DEFAULTS[k])})
    except (OSError, ValueError, AttributeError):
        pass
    if cfg["theme"] not in THEMES:
        cfg["theme"] = "hacker"
    return cfg


def menu(cfg, console):
    cfg["theme"] = Prompt.ask("Theme", choices=list(THEMES), default=cfg["theme"])
    cfg["threads"] = max(1, min(IntPrompt.ask("Threads", default=cfg["threads"]), 500))
    cfg["timeout"] = max(0.1, FloatPrompt.ask("Timeout (sec)", default=cfg["timeout"]))
    cfg["delay"] = max(0.0, FloatPrompt.ask("Delay (sec)", default=cfg["delay"]))
    cfg["check_updates"] = Confirm.ask("Start par update check?", default=cfg["check_updates"])
    try:
        PATH.write_text(json.dumps(cfg, indent=2))
        console.print("Settings saved.", style=THEMES[cfg["theme"]]["good"])
    except OSError as e:
        console.print(f"Save fail: {e}", style=THEMES[cfg["theme"]]["bad"])
