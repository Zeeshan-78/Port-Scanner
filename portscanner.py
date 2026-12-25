#!/usr/bin/env python3
"""Port-Scanner entry point. Use only on systems you own or may test."""
import argparse
import sys

import deps


def parse_args():
    p = argparse.ArgumentParser(description="Multi-mode port scanner")
    p.add_argument("-t", "--target", help="IP, domain, or CIDR (discovery)")
    p.add_argument("-p", "--ports", default="1-1024", help="80 | 22,80 | 1-1000")
    p.add_argument("-m", "--mode", choices=["tcp", "udp", "syn", "discover"], default="tcp")
    p.add_argument("--threads", type=int, help="parallel connections")
    p.add_argument("--timeout", type=float, help="seconds")
    p.add_argument("--delay", type=float, help="rate limit: seconds between probes")
    p.add_argument("--no-banner", action="store_true", help="skip banner grabbing")
    p.add_argument("-o", "--output", help="file ending in .txt, .json or .csv")
    p.add_argument("--update", action="store_true")
    return p.parse_args()


def main():
    args = parse_args()
    has_scapy = deps.ensure()  # must run before third-party imports

    import banners
    import config
    import scanner
    import updater
    from rich.console import Console
    from rich.prompt import Prompt
    from rich.table import Table

    cfg = config.load()
    console = Console()

    def theme():
        return config.THEMES[cfg["theme"]]

    def run(target, ports, mode, grab=True, output=None):
        opts = {k: cfg[k] for k in ("threads", "timeout", "delay")}
        for k in opts:
            if getattr(args, k) is not None:
                opts[k] = getattr(args, k)
        opts["threads"] = max(1, min(int(opts["threads"]), 500))
        try:
            if mode == "syn" and not has_scapy:
                raise RuntimeError("scapy install nahi hai, SYN scan band hai")
            with console.status("Scanning..."):
                result = scanner.scan(target, ports, mode, grab=grab, **opts)
        except PermissionError:
            console.print("SYN scan ke liye root chahiye (sudo).", style=theme()["bad"])
            return
        except (ValueError, OSError, RuntimeError) as e:
            console.print(f"Error: {e}", style=theme()["bad"])
            return
        table = Table(title=f"{result['target']} ({mode}) - {result['seconds']}s",
                      border_style=theme()["main"])
        for col in ("Host/Port", "State", "Service", "Banner"):
            table.add_column(col)
        rows = result["results"]
        for r in rows:
            if r["state"] != "closed":
                style = theme()["good"] if r["state"] in ("open", "up") else theme()["warn"]
                from rich.text import Text
                table.add_row(str(r["port"]), Text(r["state"], style=style),
                              r["service"], Text(r["banner"]))
        console.print(table)
        closed = sum(r["state"] == "closed" for r in rows)
        console.print(f"Checked: {len(rows)} | closed: {closed}", style=theme()["main"])
        if output:
            try:
                console.print(f"Saved: {scanner.save(result, output)}")
            except (OSError, ValueError) as e:
                console.print(f"Save fail: {e}", style=theme()["bad"])

    console.print(banners.random_banner(), style=theme()["main"], markup=False, highlight=False)

    if args.update:
        updater.update(console)
        return
    if args.target:
        run(args.target, args.ports, args.mode, not args.no_banner, args.output)
        return
    if cfg["check_updates"]:
        updater.notify(console)

    modes = {"1": "tcp", "2": "udp", "3": "syn", "4": "discover"}
    while True:
        console.print("\n[1] TCP  [2] UDP  [3] SYN  [4] Host discovery\n"
                      "[5] Settings  [6] Update  [0] Exit", style=theme()["main"], markup=False)
        choice = Prompt.ask("Option", choices=list("0123456"))
        if choice == "0":
            break
        if choice == "5":
            config.menu(cfg, console)
        elif choice == "6":
            if updater.update(console):
                break
        else:
            mode = modes[choice]
            target = Prompt.ask("Target (CIDR jaise 192.168.1.0/24)" if mode == "discover" else "Target").strip()
            ports = "" if mode == "discover" else Prompt.ask("Ports", default="1-1024")
            output = Prompt.ask("Save file (khali = nahi)", default="").strip()
            run(target, ports, mode, output=output or None)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nBye!")
        sys.exit(0)
