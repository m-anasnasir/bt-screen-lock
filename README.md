# Wi-Fi Phone Screen Lock

Automatically lock your laptop screen when your phone is no longer reachable on local Wi-Fi.

## Features

- 🔒 Automatically locks screen when your phone is unreachable
- 📶 Uses local Wi-Fi ping checks (more stable than BLE advertising)
- ⚙️ Configurable check interval, timeout, ping timeout, and miss threshold
- 🪟 Windows compatible
- 📝 Logging with timestamps

## Installation

1. Install Python:
```bash
pip install -r requirements.txt
```

No third-party dependencies are required.

## Setup

1. Run the setup wizard:
```bash
python main.py setup
```

2. Enter your phone name (optional label)
3. Enter your phone local IP address (example: `192.168.1.25`)
4. Configure check interval and timeout values

## Usage

Start the monitor:
```bash
python main.py
```

The program will:
- Ping your phone IP on each check interval
- Lock the screen if the phone stays unreachable for the configured timeout period
- Log all events with timestamps

Press `Ctrl+C` to stop monitoring.

## Configuration

Settings are stored in `config.json`:
- `phone_name`: Friendly name for logs
- `phone_ip`: Phone local Wi-Fi IP address
- `scan_interval`: Seconds between checks (default: 3)
- `timeout_threshold`: Seconds unreachable before lock (default: 15)
- `min_consecutive_misses`: Required failed checks before lock (default: 3)
- `ping_timeout_ms`: Ping timeout per check in milliseconds (default: 1200)

## How It Works

1. Sends one ping to your phone every `scan_interval` seconds
2. If ping succeeds, phone is considered present
3. If ping fails repeatedly and unreachable time exceeds `timeout_threshold`, screen locks

## Tips

- Keep phone and laptop on the same Wi-Fi network
- Assign a reserved/static IP to your phone in your router if possible
- Recommended start: `scan_interval=3`, `timeout_threshold=20`, `min_consecutive_misses=3`, `ping_timeout_ms=1200`
