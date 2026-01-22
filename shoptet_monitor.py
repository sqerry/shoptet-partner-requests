#!/usr/bin/env python3
"""
Shoptet Partner Requests Monitor
Checks for new requests and sends macOS notifications
"""

import urllib.request
import urllib.error
import ssl
import re
import json
import sys
import subprocess
from pathlib import Path
from html import unescape

# Check if running manually (shows "no new requests" notification)
MANUAL_MODE = "--manual" in sys.argv

# Configuration
URL = "https://partneri.shoptet.cz/poptavky/?filterby=active"
STATE_FILE = Path.home() / "Library/Scripts/shoptet-monitor/seen_requests.json"
LOG_FILE = Path.home() / "Library/Scripts/shoptet-monitor/monitor.log"

def log(message):
    """Log message to file"""
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] {message}\n")
    print(f"[{timestamp}] {message}")

def send_notification(title, body, url):
    """Send macOS notification with clickable link"""
    # Escape quotes for AppleScript
    title_escaped = title.replace('"', '\\"').replace("'", "'")
    body_escaped = body.replace('"', '\\"').replace("'", "'")

    # Truncate body if too long for notification
    if len(body_escaped) > 200:
        body_escaped = body_escaped[:197] + "..."

    script = f'''
    display notification "{body_escaped}" with title "Shoptet: Nová poptávka" subtitle "{title_escaped}" sound name "Glass"
    '''

    subprocess.run(["osascript", "-e", script], capture_output=True)

    # Also copy link to clipboard for easy access (optional - comment out if not wanted)
    # subprocess.run(["osascript", "-e", f'set the clipboard to "{url}"'], capture_output=True)

    log(f"Notification sent: {title}")

def fetch_page():
    """Fetch the Shoptet requests page"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    }

    # Create SSL context (macOS Python often has cert issues)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    try:
        req = urllib.request.Request(URL, headers=headers)
        with urllib.request.urlopen(req, timeout=30, context=ctx) as response:
            return response.read().decode('utf-8')
    except urllib.error.URLError as e:
        log(f"Error fetching page: {e}")
        return None

def parse_requests(html):
    """Parse request thumbnails from HTML"""
    requests = []

    # Pattern to match request-thumbnail anchor tags
    pattern = r'<a\s+class="request-thumbnail[^"]*"\s+href="([^"]+)"[^>]*id="([^"]*)"[^>]*data-text="([^"]*)"[^>]*>'

    # Find all request thumbnails
    for match in re.finditer(pattern, html):
        url = match.group(1)
        request_id = match.group(2)
        title = unescape(match.group(3))

        # Find the description for this request
        # Look for the content after this match
        start_pos = match.end()
        end_pos = html.find('</a>', start_pos)
        block = html[start_pos:end_pos] if end_pos > start_pos else ""

        # Extract description from request-thumbnail-content
        desc_match = re.search(r'<p class="request-thumbnail-content[^"]*"[^>]*>\s*(.*?)\s*</p>', block, re.DOTALL)
        description = ""
        if desc_match:
            # Clean up the description
            description = desc_match.group(1).strip()
            description = re.sub(r'<[^>]+>', '', description)  # Remove HTML tags
            description = re.sub(r'\s+', ' ', description)  # Normalize whitespace
            description = unescape(description)

        requests.append({
            'url': url,
            'id': request_id,
            'title': title,
            'description': description
        })

    return requests

def load_seen_requests():
    """Load previously seen request URLs"""
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE, 'r') as f:
                return set(json.load(f))
        except (json.JSONDecodeError, IOError):
            return set()
    return set()

def save_seen_requests(seen_urls):
    """Save seen request URLs"""
    with open(STATE_FILE, 'w') as f:
        json.dump(list(seen_urls), f, indent=2)

def main():
    log("Starting Shoptet monitor check...")

    # Fetch page
    html = fetch_page()
    if not html:
        log("Failed to fetch page, aborting")
        return

    # Parse requests
    requests = parse_requests(html)
    log(f"Found {len(requests)} active requests")

    if not requests:
        log("No requests found on page")
        return

    # Load seen requests
    seen_urls = load_seen_requests()
    is_first_run = len(seen_urls) == 0

    # Find new requests
    new_requests = [r for r in requests if r['url'] not in seen_urls]

    if is_first_run:
        log(f"First run - saving {len(requests)} requests without notifications")
        # On first run, just save all current requests without notifying
        all_urls = {r['url'] for r in requests}
        save_seen_requests(all_urls)

        # Send a single notification that monitoring has started
        subprocess.run([
            "osascript", "-e",
            'display notification "Monitoring started. You will be notified about new requests." with title "Shoptet Monitor" sound name "Glass"'
        ], capture_output=True)
    else:
        if new_requests:
            log(f"Found {len(new_requests)} NEW requests!")

            # Send notification for each new request
            for req in new_requests:
                send_notification(
                    title=req['title'],
                    body=req['description'],
                    url=req['url']
                )
                log(f"  - {req['title']}: {req['url']}")
        else:
            log("No new requests found")
            if MANUAL_MODE:
                subprocess.run([
                    "osascript", "-e",
                    f'display notification "Žádné nové poptávky. Celkem {len(requests)} aktivních." with title "Shoptet Monitor" sound name "Pop"'
                ], capture_output=True)

        # Only keep currently active requests (removes closed/old ones)
        current_urls = {r['url'] for r in requests}
        save_seen_requests(current_urls)

    log("Check complete")

if __name__ == "__main__":
    main()
