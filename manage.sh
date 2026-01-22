#!/bin/bash
# Shoptet Monitor Management Script

PLIST="$HOME/Library/LaunchAgents/com.shoptet.monitor.plist"
SCRIPT_DIR="$HOME/Library/Scripts/shoptet-monitor"

case "$1" in
    start)
        echo "Starting Shoptet monitor..."
        launchctl load "$PLIST"
        echo "Monitor started. It will check every 6 hours."
        echo "First check running now..."
        ;;
    stop)
        echo "Stopping Shoptet monitor..."
        launchctl unload "$PLIST"
        echo "Monitor stopped."
        ;;
    restart)
        echo "Restarting Shoptet monitor..."
        launchctl unload "$PLIST" 2>/dev/null
        launchctl load "$PLIST"
        echo "Monitor restarted."
        ;;
    status)
        if launchctl list | grep -q "com.shoptet.monitor"; then
            echo "Shoptet monitor is RUNNING"
            echo ""
            echo "Last log entries:"
            tail -10 "$SCRIPT_DIR/monitor.log" 2>/dev/null || echo "(no logs yet)"
        else
            echo "Shoptet monitor is STOPPED"
        fi
        ;;
    check)
        echo "Running manual check..."
        python3 "$SCRIPT_DIR/shoptet_monitor.py"
        ;;
    logs)
        echo "=== Monitor Log ==="
        cat "$SCRIPT_DIR/monitor.log" 2>/dev/null || echo "(no logs yet)"
        ;;
    reset)
        echo "Resetting seen requests (will re-detect all current requests as new)..."
        rm -f "$SCRIPT_DIR/seen_requests.json"
        echo "Reset complete. Next check will treat all requests as baseline."
        ;;
    *)
        echo "Shoptet Monitor - Usage:"
        echo ""
        echo "  $0 start   - Start the background monitor"
        echo "  $0 stop    - Stop the background monitor"
        echo "  $0 restart - Restart the monitor"
        echo "  $0 status  - Check if monitor is running"
        echo "  $0 check   - Run a manual check now"
        echo "  $0 logs    - View the log file"
        echo "  $0 reset   - Clear seen requests (fresh start)"
        echo ""
        ;;
esac
