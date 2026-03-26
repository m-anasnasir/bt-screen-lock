import ctypes
import ipaddress
import json
import os
import subprocess
import time
from datetime import datetime


class WifiPhoneScreenLock:
    def __init__(self, config_file='config.json'):
        self.config_file = config_file
        self.config = self.load_config()
        self.phone_ip = self.config.get('phone_ip', '')
        self.phone_name = self.config.get('phone_name', 'Phone')
        self.scan_interval = self.config.get('scan_interval', 3)
        self.timeout_threshold = self.config.get('timeout_threshold', 15)
        self.min_consecutive_misses = self.config.get('min_consecutive_misses', 3)
        self.ping_timeout_ms = self.config.get('ping_timeout_ms', 1200)
        self.consecutive_misses = 0
        self.last_seen = None
        self.is_locked = False

    def load_config(self):
        """Load configuration from JSON file."""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                return json.load(f)
        return {}

    def save_config(self, config):
        """Save configuration to JSON file."""
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=4)

    def lock_screen(self):
        """Lock the Windows screen."""
        if not self.is_locked:
            ctypes.windll.user32.LockWorkStation()
            self.is_locked = True
            self.log("Screen locked - Phone unreachable")

    def log(self, message):
        """Log messages with timestamp."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] {message}")

    def ping_phone(self):
        """Return True if the configured phone IP responds to ping."""
        if not self.phone_ip:
            return False

        command = ["ping", "-n", "1", "-w", str(self.ping_timeout_ms), self.phone_ip]
        try:
            result = subprocess.run(
                command,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
            return result.returncode == 0
        except Exception as e:
            self.log(f"Error pinging phone: {e}")
            return False

    def monitor_loop(self):
        """Main monitoring loop."""
        self.log(f"Starting Wi-Fi monitor for phone: {self.phone_name} ({self.phone_ip})")
        self.log(
            f"Scan interval: {self.scan_interval}s, Timeout threshold: {self.timeout_threshold}s, "
            f"Min consecutive misses: {self.min_consecutive_misses}, Ping timeout: {self.ping_timeout_ms}ms"
        )

        while True:
            phone_reachable = self.ping_phone()

            if phone_reachable:
                self.last_seen = time.time()
                self.consecutive_misses = 0
                if self.is_locked:
                    self.is_locked = False
                    self.log("Phone reachable again")
            else:
                self.consecutive_misses += 1
                if self.last_seen is not None:
                    elapsed = time.time() - self.last_seen
                    if (
                        elapsed >= self.timeout_threshold
                        and self.consecutive_misses >= self.min_consecutive_misses
                        and not self.is_locked
                    ):
                        self.lock_screen()

            time.sleep(self.scan_interval)

    def run(self):
        """Start the monitor."""
        if not self.phone_ip:
            self.log("ERROR: No phone IP configured!")
            self.log("Please run setup first.")
            return

        try:
            ipaddress.ip_address(self.phone_ip)
        except ValueError:
            self.log(f"ERROR: Invalid phone IP in config: {self.phone_ip}")
            self.log("Please run setup again.")
            return

        try:
            self.monitor_loop()
        except KeyboardInterrupt:
            self.log("\nMonitoring stopped by user")

def setup_device():
    """Setup wizard to configure the phone Wi-Fi monitor."""
    print("\n=== Wi-Fi Phone Screen Lock Setup ===\n")
    print("Tip: Connect phone and laptop to the same Wi-Fi network.")
    print("Find your phone local IP in router client list or phone Wi-Fi details.\n")

    phone_name = input("Phone name (e.g., Anas Phone): ").strip() or "Phone"
    phone_ip = input("Phone local IP (e.g., 192.168.1.25): ").strip()
    scan_interval_raw = input("Check interval in seconds (default: 3): ").strip()
    timeout_threshold_raw = input("Offline timeout in seconds (default: 15): ").strip()
    min_misses_raw = input("Min consecutive failed checks (default: 3): ").strip()
    ping_timeout_raw = input("Ping timeout in ms (default: 1200): ").strip()

    try:
        ipaddress.ip_address(phone_ip)
        scan_interval = int(scan_interval_raw) if scan_interval_raw else 3
        timeout_threshold = int(timeout_threshold_raw) if timeout_threshold_raw else 15
        min_consecutive_misses = int(min_misses_raw) if min_misses_raw else 3
        ping_timeout_ms = int(ping_timeout_raw) if ping_timeout_raw else 1200
    except ValueError:
        print("Invalid input! Please enter valid numbers and a valid IP address.")
        return

    if scan_interval <= 0 or timeout_threshold <= 0 or min_consecutive_misses <= 0 or ping_timeout_ms <= 0:
        print("Invalid input! All numeric values must be greater than zero.")
        return

    config = {
        "phone_name": phone_name,
        "phone_ip": phone_ip,
        "scan_interval": scan_interval,
        "timeout_threshold": timeout_threshold,
        "min_consecutive_misses": min_consecutive_misses,
        "ping_timeout_ms": ping_timeout_ms,
    }

    lock = WifiPhoneScreenLock()
    lock.save_config(config)

    print("\nConfiguration saved!")
    print(f"Phone: {phone_name} ({phone_ip})")
    print(f"Check interval: {scan_interval}s")
    print(f"Offline timeout: {timeout_threshold}s")
    print(f"Min consecutive failed checks: {min_consecutive_misses}")
    print(f"Ping timeout: {ping_timeout_ms}ms")

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "setup":
        setup_device()
    else:
        lock = WifiPhoneScreenLock()
        lock.run()
