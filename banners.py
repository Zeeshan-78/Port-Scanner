"""Random startup banners."""
import random

from pyfiglet import Figlet

FONTS = ["slant", "standard", "big", "doom", "small", "banner3", "digital", "shadow"]
TAGS = ["Scan smart, scan legal.", "Sirf ijazat wale targets.", "Know your open doors."]


def random_banner():
    try:
        art = Figlet(font=random.choice(FONTS), width=80).renderText("Port Scanner")
    except Exception:  # font not available
        art = "=== PORT SCANNER ===\n"
    return f"{art}  by Zeeshan-78 | {random.choice(TAGS)}"
