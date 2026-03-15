"""
BT Proximity Lock - Auto lock/unlock Windows screen based on phone Bluetooth proximity
Uses 'bleak' (BLE) for scanning - no build issues on Windows.
"""

import asyncio
import ctypes
import subprocess
import time
import threading
import json
import os
import sys
import logging
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────────────
CONFIG_FILE = Path(os.environ.get("APPDATA", ".")) / "BtProximityLock" / "config.json"
LOG_FILE    = Path(os.environ.get("APPDATA", ".")) / "BtProximityLock" / "bt_lock.log"

DEFAULT_CONFIG = {
    "phone_mac": "C8:BD:4D:D3:64:73",
    "phone_name": "Anas | Samsung A32",
    "scan_interval": 8,
    "miss_threshold": 3,
    "auto_unlock": True,
    "windows_password": "1980",
    "enabled": True,
}

# ── Logging ───────────────────────────────────────────────────────────────────
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("bt_lock")

# ── Config helpers ────────────────────────────────────────────────────────────
def load_config() -> dict:
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE) as f:
            cfg = json.load(f)
        for k, v in DEFAULT_CONFIG.items():
            cfg.setdefault(k, v)
        return cfg
    return dict(DEFAULT_CONFIG)

def save_config(cfg: dict):
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=2)
    log.info("Config saved.")

# ── Windows actions ───────────────────────────────────────────────────────────
def lock_screen():
    log.info("Locking screen...")
    ctypes.windll.user32.LockWorkStation()

def unlock_screen(password: str):
    log.info("Attempting auto-unlock...")
    if not password:
        log.warning("No password configured - skipping auto-unlock.")
        return
    ctypes.windll.user32.SendMessageW(0xFFFF, 0x0112, 0xF170, -1)
    time.sleep(1)
    ps_script = f"""
Add-Type -AssemblyName System.Windows.Forms
Start-Sleep -Milliseconds 800
[System.Windows.Forms.SendKeys]::SendWait('{password}')
Start-Sleep -Milliseconds 300
[System.Windows.Forms.SendKeys]::SendWait('{{ENTER}}')
"""
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
            check=True, capture_output=True
        )
        log.info("Auto-unlock command sent.")
    except subprocess.CalledProcessError as e:
        log.error(f"Auto-unlock failed: {e.stderr.decode()}")

# ── Bluetooth scanner (bleak BLE) ─────────────────────────────────────────────
async def scan_for_device(target_mac: str, duration: float = 6.0) -> bool:
    from bleak import BleakScanner
    target = target_mac.upper()
    try:
        devices = await BleakScanner.discover(timeout=duration)
        found_macs = [d.address.upper() for d in devices]
        log.debug(f"Seen: {found_macs}")
        return target in found_macs
    except Exception as e:
        log.error(f"BLE scan error: {e}")
        return False

def is_phone_nearby(mac: str) -> bool:
    return asyncio.run(scan_for_device(mac))

# ── Main monitor loop ─────────────────────────────────────────────────────────
class ProximityMonitor:
    def __init__(self):
        self.cfg = load_config()
        self._stop_event = threading.Event()
        self._locked = False
        self._miss_count = 0

    def reload_config(self):
        self.cfg = load_config()

    def run(self):
        log.info("Proximity monitor started.")
        while not self._stop_event.is_set():
            self.reload_config()
            if not self.cfg["enabled"]:
                time.sleep(self.cfg["scan_interval"])
                continue
            mac = self.cfg["phone_mac"]
            if not mac:
                log.warning("No phone MAC configured. Edit: " + str(CONFIG_FILE))
                time.sleep(10)
                continue

            nearby = is_phone_nearby(mac)
            log.info(f"Phone nearby: {nearby}  misses: {self._miss_count}  locked: {self._locked}")

            if not nearby:
                self._miss_count += 1
                if not self._locked and self._miss_count >= self.cfg["miss_threshold"]:
                    lock_screen()
                    self._locked = True
            else:
                if self._locked and self.cfg["auto_unlock"]:
                    unlock_screen(self.cfg["windows_password"])
                    self._locked = False
                self._miss_count = 0

            time.sleep(self.cfg["scan_interval"])
        log.info("Proximity monitor stopped.")

    def start(self):
        self._thread = threading.Thread(target=self.run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop_event.set()

# ── System tray ───────────────────────────────────────────────────────────────
def run_tray(monitor: ProximityMonitor):
    try:
        import pystray
        from PIL import Image, ImageDraw

        def make_icon():
            img = Image.new("RGB", (64, 64), color="#1a1a2e")
            d = ImageDraw.Draw(img)
            d.ellipse([14, 14, 50, 50], fill="#00d4ff")
            d.ellipse([24, 24, 40, 40], fill="#1a1a2e")
            return img

        def on_toggle(icon, item):
            monitor.cfg["enabled"] = not monitor.cfg["enabled"]
            save_config(monitor.cfg)

        def on_lock_now(icon, item):
            lock_screen()

        def on_open_config(icon, item):
            os.startfile(CONFIG_FILE)

        def on_open_log(icon, item):
            os.startfile(LOG_FILE)

        def on_quit(icon, item):
            monitor.stop()
            icon.stop()

        menu = pystray.Menu(
            pystray.MenuItem("BT Proximity Lock", None, enabled=False),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Toggle Enable/Disable", on_toggle),
            pystray.MenuItem("Lock Now",              on_lock_now),
            pystray.MenuItem("Open Config",           on_open_config),
            pystray.MenuItem("Open Log",              on_open_log),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", on_quit),
        )

        icon = pystray.Icon("bt_lock", make_icon(), "BT Proximity Lock", menu)
        monitor.start()
        icon.run()

    except ImportError:
        log.warning("pystray/Pillow not installed - running in console mode.")
        monitor.run()

# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if not CONFIG_FILE.exists():
        save_config(DEFAULT_CONFIG)
        print(f"\nConfig created at:\n   {CONFIG_FILE}")
        print("\nSet your phone_mac and windows_password, then re-run.\n")
        os.startfile(CONFIG_FILE)
        sys.exit(0)

    monitor = ProximityMonitor()
    run_tray(monitor)