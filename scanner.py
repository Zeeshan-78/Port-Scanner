"""Scan engines: asyncio TCP, threaded UDP, SYN, host discovery, reports."""
import asyncio
import csv
import ipaddress
import json
import logging
import socket
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime


def parse_ports(text):
    ports = set()
    for part in text.split(","):
        start, _, end = part.strip().partition("-")
        start, end = int(start), int(end or start)
        if not 1 <= start <= end <= 65535:
            raise ValueError(f"ghalat port range: {part}")
        ports.update(range(start, end + 1))
    return sorted(ports)


def service(port, proto="tcp"):
    try:
        return socket.getservbyport(port, proto)
    except OSError:
        return "unknown"


def row(port, state, svc="", banner=""):
    return {"port": port, "state": state, "service": svc, "banner": banner}


async def grab_banner(reader, writer, host, port, timeout):
    try:
        if port in (80, 8000, 8080):
            writer.write(f"HEAD / HTTP/1.0\r\nHost: {host}\r\n\r\n".encode())
            await writer.drain()
        data = await asyncio.wait_for(reader.read(1024), timeout)
    except (OSError, asyncio.TimeoutError):
        return ""
    lines = data.decode(errors="replace").splitlines()
    server = [x for x in lines if x.lower().startswith("server:")]
    text = (server or lines or [""])[0]
    return "".join(c for c in text if c.isprintable())[:60]


async def tcp_scan(ip, host, ports, threads, timeout, delay, grab):
    limit = asyncio.Semaphore(threads)

    async def probe(port):
        async with limit:
            try:
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(ip, port), timeout)
            except ConnectionRefusedError:
                return row(port, "closed", service(port))
            except (OSError, asyncio.TimeoutError):
                return row(port, "filtered", service(port))
            banner = await grab_banner(reader, writer, host, port, timeout) if grab else ""
            writer.close()
            return row(port, "open", service(port), banner)

    tasks = []
    for port in ports:
        tasks.append(asyncio.create_task(probe(port)))
        if delay:
            await asyncio.sleep(delay)
    return await asyncio.gather(*tasks)


def udp_probe(ip, port, timeout):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(timeout)
        try:
            s.connect((ip, port))
            s.send(b"\x00")
            s.recv(1024)
            state = "open"
        except socket.timeout:
            state = "open|filtered"
        except ConnectionRefusedError:
            state = "closed"
        except OSError:
            state = "filtered"
    return row(port, state, service(port, "udp"))


def syn_probe(ip, port, timeout):
    logging.getLogger("scapy.runtime").setLevel(logging.ERROR)
    from scapy.all import IP, TCP, conf, sr1
    conf.verb = 0
    reply = sr1(IP(dst=ip) / TCP(dport=port, flags="S"), timeout=timeout)
    state = "filtered"
    if reply is not None and reply.haslayer(TCP):
        flags = int(reply[TCP].flags)
        if flags & 0x12 == 0x12:  # SYN+ACK; the OS sends RST itself
            state = "open"
        elif flags & 0x04:
            state = "closed"
    return row(port, state, service(port))


def host_up(ip, timeout):
    """TCP ping: an accepted or refused connection means the host answers."""
    for port in (80, 443, 22, 445, 3389):
        with socket.socket() as s:
            s.settimeout(timeout)
            try:
                s.connect((ip, port))
                return row(ip, "up", f"tcp/{port}")
            except ConnectionRefusedError:
                return row(ip, "up", f"tcp/{port}")
            except OSError:
                pass
    return row(ip, "closed")


def threaded(func, items, threads, delay):
    with ThreadPoolExecutor(max_workers=threads) as pool:
        futures = []
        for item in items:
            futures.append(pool.submit(func, item))
            time.sleep(delay)
        return [f.result() for f in futures]


def scan(target, ports, mode, threads=100, timeout=1.0, delay=0.0, grab=True):
    if not target:
        raise ValueError("target khali hai")
    start = time.time()
    if mode == "discover":
        net = ipaddress.ip_network(target, strict=False)
        if net.version != 4 or net.num_addresses > 1024:
            raise ValueError("sirf IPv4, /22 ya chota network")
        hosts = [str(h) for h in net.hosts()] or [str(net.network_address)]
        results = threaded(lambda h: host_up(h, timeout), hosts, threads, delay)
        ip = target
    else:
        ip = socket.gethostbyname(target)
        plist = parse_ports(ports)
        if mode == "tcp":
            results = asyncio.run(tcp_scan(ip, target, plist, threads, timeout, delay, grab))
        elif mode == "udp":
            results = threaded(lambda p: udp_probe(ip, p, timeout), plist, threads, delay)
        else:  # SYN runs one by one so replies do not get mixed
            results = threaded(lambda p: syn_probe(ip, p, timeout), plist, 1, delay)
    return {"target": target, "ip": ip, "mode": mode,
            "time": datetime.now().isoformat(timespec="seconds"),
            "seconds": round(time.time() - start, 2), "results": results}


def save(result, path):
    ext = path.lower().rsplit(".", 1)[-1]
    if ext not in ("json", "csv", "txt"):
        raise ValueError("file .txt, .json ya .csv honi chahiye")
    with open(path, "w", newline="", encoding="utf-8") as f:
        if ext == "json":
            json.dump(result, f, indent=2)
        elif ext == "csv":
            w = csv.DictWriter(f, fieldnames=["port", "state", "service", "banner"])
            w.writeheader()
            for r in result["results"]:
                safe = dict(r)
                if safe["banner"].startswith(("=", "+", "-", "@")):
                    safe["banner"] = "'" + safe["banner"]  # no spreadsheet formulas
                w.writerow(safe)
        else:
            f.write(f"{result['target']} ({result['ip']}) {result['mode']} {result['time']}\n")
            for r in result["results"]:
                if r["state"] != "closed":
                    f.write(f"{r['port']}\t{r['state']}\t{r['service']}\t{r['banner']}\n")
    return path
