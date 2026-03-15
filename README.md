# BT Proximity Lock

Automatically locks your Windows screen when your phone moves out of Bluetooth range, and unlocks it when you return.

## Files

| File | Purpose |
| --- | --- |
| `bt_lock.py` | Main app (runs in system tray) |
| `scan_devices.py` | Finds nearby Bluetooth MAC addresses |
| `run.bat` | Installs dependencies and launches the app |
| `scan_devices.bat` | Runs the scanner helper |
| `requirements.txt` | Python dependencies |

## Setup

### 1. Prerequisites

- Python 3.9 or newer installed from <https://python.org>
- Windows 10 or Windows 11
- A Bluetooth adapter on your laptop

### 2. Find your phone MAC address

1. Turn Bluetooth on your phone and make it discoverable.
2. Run `scan_devices.bat`.
3. Wait for scan results.
4. Copy your phone MAC (example: `AA:BB:CC:DD:EE:FF`).

### 3. First run

1. Run `run.bat`.
2. On first run, the app creates and opens:

```text
%APPDATA%\BtProximityLock\config.json
```

### 4. Edit config

Set your values in `config.json`:

```json
{
  "phone_mac": "AA:BB:CC:DD:EE:FF",
  "phone_name": "My Phone",
  "scan_interval": 5,
  "miss_threshold": 3,
  "auto_unlock": true,
  "windows_password": "YourPassword",
  "enabled": true
}
```

Password is stored as plain text. Use this only on a trusted personal machine.

### 5. Run normally

Run `run.bat` again. The app starts and shows a tray icon.

## Tray menu options

- `Toggle Enable/Disable`: Pause or resume monitoring
- `Lock Now`: Lock the screen immediately
- `Open Config`: Open config file
- `Open Log`: Open log file
- `Quit`: Exit the app

## Troubleshooting

| Problem | Fix |
| --- | --- |
| Phone not found in scan | Keep phone discoverable and close to laptop |
| App fails on launch | Run `python -m pip install -r requirements.txt` |
| Unlock does not trigger | Verify `windows_password` in config |
| Frequent false locks | Increase `miss_threshold` or `scan_interval` |

## Requirements

```text
bleak>=0.21.0
pystray>=0.19.5
Pillow>=10.0.0
```