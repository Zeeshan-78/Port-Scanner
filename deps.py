"""Dependency check and auto-install with mirror fallback (stdlib only)."""
import importlib
import importlib.util
import subprocess
import sys

PACKAGES = {"rich": True, "pyfiglet": True, "scapy": False}  # name: required
MIRRORS = [
    "https://pypi.org/simple",
    "https://pypi.tuna.tsinghua.edu.cn/simple",
    "https://mirrors.aliyun.com/pypi/simple",
]


def installed(name):
    return importlib.util.find_spec(name) is not None


def pip_install(name, mirror):
    cmd = [sys.executable, "-m", "pip", "install", name, "--index-url", mirror,
           "--timeout", "20", "--disable-pip-version-check"]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if res.returncode and "externally-managed-environment" in res.stderr:
            # Kali/Debian (PEP 668): install for this user only
            res = subprocess.run(cmd + ["--user", "--break-system-packages"],
                                 capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired):
        return False
    importlib.invalidate_caches()
    if sys.prefix == sys.base_prefix:  # make a new --user folder visible
        import site
        site.addsitedir(site.getusersitepackages())
    return res.returncode == 0 and installed(name)


def ensure():
    """Install missing packages. Returns True if scapy is available."""
    for name, required in PACKAGES.items():
        if installed(name):
            continue
        print(f"[!] '{name}' missing, installing...")
        for i, mirror in enumerate(MIRRORS, 1):
            print(f"    mirror {i}: {mirror}")
            if pip_install(name, mirror):
                print(f"[+] {name} installed")
                break
        else:
            print(f"[x] {name} install nahi hua. Manual install karein:\n"
                  f"    {sys.executable} -m pip install {name}\n"
                  f"    Kali: sudo apt install python3-{name}")
            if required:
                sys.exit(1)
    return installed("scapy")
