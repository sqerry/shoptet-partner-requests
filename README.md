# Shoptet Partner Requests Monitor

A lightweight macOS background service that monitors [Shoptet Partner Requests](https://partneri.shoptet.cz/poptavky/?filterby=active) and sends native notifications when new requests appear.

## Features

- Checks for new partner requests every 6 hours
- Sends individual macOS notifications for each new request
- Runs silently in the background using launchd
- Survives reboots - starts automatically on login
- Zero dependencies - uses only Python standard library

## Installation

1. Clone the repository:
```bash
git clone https://github.com/sqerry/shiotet-partner-requests.git ~/Library/Scripts/shoptet-monitor
```

2. Copy the launchd plist to LaunchAgents:
```bash
cat > ~/Library/LaunchAgents/com.shoptet.monitor.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.shoptet.monitor</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>$HOME/Library/Scripts/shoptet-monitor/shoptet_monitor.py</string>
    </array>
    <key>StartInterval</key>
    <integer>21600</integer>
    <key>RunAtLoad</key>
    <true/>
    <key>StandardOutPath</key>
    <string>$HOME/Library/Scripts/shoptet-monitor/stdout.log</string>
    <key>StandardErrorPath</key>
    <string>$HOME/Library/Scripts/shoptet-monitor/stderr.log</string>
</dict>
</plist>
EOF
```

Note: Replace `$HOME` with your actual home directory path (e.g., `/Users/yourname`).

3. Start the service:
```bash
launchctl load ~/Library/LaunchAgents/com.shoptet.monitor.plist
```

## Usage

### Management Script

```bash
./manage.sh status   # Check if monitor is running
./manage.sh check    # Run a manual check now
./manage.sh logs     # View the log file
./manage.sh stop     # Stop the monitor
./manage.sh start    # Start the monitor
./manage.sh restart  # Restart the monitor
./manage.sh reset    # Clear seen requests (fresh start)
```

### Manual Run

```bash
python3 shoptet_monitor.py
```

## How It Works

1. Fetches the active requests page from Shoptet partners portal
2. Parses all `.request-thumbnail` elements
3. Compares against previously seen requests (stored in `seen_requests.json`)
4. Sends a macOS notification for each new request
5. Updates the seen requests list

On first run, it saves all current requests as baseline without sending notifications.

## Files

| File | Description |
|------|-------------|
| `shoptet_monitor.py` | Main monitoring script |
| `manage.sh` | Management helper script |
| `seen_requests.json` | Tracks previously seen requests (auto-generated) |
| `monitor.log` | Activity log (auto-generated) |

## Configuration

Edit `shoptet_monitor.py` to change:
- `URL` - The page to monitor
- `StartInterval` in plist - Check frequency (default: 21600 seconds = 6 hours)

## Requirements

- macOS
- Python 3 (comes pre-installed on macOS)

## License

MIT
