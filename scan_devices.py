"""
scan_devices.py - Scan for nearby BLE devices to find your phone's MAC address.
Run this FIRST, then paste the MAC into config.json.
"""

import asyncio
from bleak import BleakScanner

async def scan():
    print("\nScanning for nearby Bluetooth devices (~8 seconds)...")
    print("Make sure your phone Bluetooth is ON.\n")

    results = await BleakScanner.discover(timeout=8.0, return_adv=True)

    if not results:
        print("No devices found. Make sure Bluetooth is ON on your phone and try again.")
        return

    # results is a dict: { address: (BLEDevice, AdvertisementData) }
    entries = []
    for address, (device, adv) in results.items():
        name = device.name or adv.local_name or "(unknown)"
        rssi = adv.rssi if hasattr(adv, "rssi") else None
        entries.append((name, address, rssi))

    # Sort by signal strength
    entries.sort(key=lambda x: x[2] or -999, reverse=True)

    print(f"{'#':<4} {'Name':<35} {'MAC Address':<20} {'Signal (RSSI)'}")
    print("-" * 75)
    for i, (name, address, rssi) in enumerate(entries, 1):
        rssi_str = f"{rssi} dBm" if rssi is not None else "?"
        print(f"{i:<4} {name:<35} {address:<20} {rssi_str}")

    print("\n👉 Copy your phone's MAC address into config.json under 'phone_mac'.")
    print(f"   Config location: %APPDATA%\\BtProximityLock\\config.json\n")

if __name__ == "__main__":
    asyncio.run(scan())