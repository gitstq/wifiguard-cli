"""
WiFiGuard Command Line Interface
Main entry point and command handlers
"""

import argparse
import sys
import json
import os
from typing import Optional

from .core import RSSIAnalyzer, DeviceFingerprinter, NetworkMonitor
from .scanner import LANScanner
from .tui import TUIDashboard


def create_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser"""
    parser = argparse.ArgumentParser(
        prog="wifiguard",
        description="🛡️ WiFiGuard-CLI - Lightweight Wi-Fi Signal Analysis & LAN Security Monitoring Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  wifiguard                          Launch interactive TUI dashboard
  wifiguard scan                     Quick network scan
  wifiguard scan --network 10.0.0.0/24  Scan specific network
  wifiguard monitor                  Start continuous monitoring
  wifiguard detect                   Wi-Fi presence detection mode
  wifiguard export --output scan.json   Export results to JSON

For more information: https://github.com/gitstq/wifiguard-cli
        """
    )

    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 1.0.0"
    )

    parser.add_argument(
        "--network", "-n",
        default=None,
        help="Target network range (default: auto-detect, e.g., 192.168.1.0/24)"
    )

    parser.add_argument(
        "--timeout", "-t",
        type=float,
        default=1.0,
        help="Connection timeout in seconds (default: 1.0)"
    )

    parser.add_argument(
        "--alert-threshold",
        type=int,
        default=5,
        help="Alert threshold for port scan detection (default: 5)"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Scan command
    scan_parser = subparsers.add_parser(
        "scan",
        help="Perform network scan",
        description="Scan LAN for devices and fingerprint them"
    )
    scan_parser.add_argument(
        "--output", "-o",
        default=None,
        help="Export scan results to JSON file"
    )
    scan_parser.add_argument(
        "--quick",
        action="store_true",
        help="Quick ping sweep only"
    )

    # Monitor command
    monitor_parser = subparsers.add_parser(
        "monitor",
        help="Start continuous monitoring",
        description="Continuously monitor network for changes and anomalies"
    )
    monitor_parser.add_argument(
        "--interval",
        type=int,
        default=60,
        help="Scan interval in seconds (default: 60)"
    )
    monitor_parser.add_argument(
        "--duration",
        type=int,
        default=None,
        help="Monitoring duration in minutes (default: infinite)"
    )

    # Detect command
    detect_parser = subparsers.add_parser(
        "detect",
        help="Wi-Fi presence detection",
        description="Detect human presence via Wi-Fi RSSI fluctuations"
    )
    detect_parser.add_argument(
        "--window",
        type=int,
        default=30,
        help="RSSI analysis window size (default: 30)"
    )
    detect_parser.add_argument(
        "--threshold",
        type=float,
        default=3.0,
        help="Presence detection threshold (default: 3.0)"
    )

    # Export command
    export_parser = subparsers.add_parser(
        "export",
        help="Export scan results",
        description="Export scan results and alerts to file"
    )
    export_parser.add_argument(
        "--output", "-o",
        required=True,
        help="Output file path"
    )
    export_parser.add_argument(
        "--format",
        choices=["json", "csv"],
        default="json",
        help="Export format (default: json)"
    )

    # Alert command
    alert_parser = subparsers.add_parser(
        "alerts",
        help="View security alerts",
        description="View detected security alerts"
    )
    alert_parser.add_argument(
        "--clear",
        action="store_true",
        help="Clear alert history"
    )

    return parser


def handle_scan(args) -> int:
    """Handle scan command"""
    scanner = LANScanner(network_range=args.network)

    if args.quick:
        print("🔍 Quick ping sweep...")
        online = scanner.quick_scan()
        print(f"✓ Found {len(online)} online devices:")
        for ip in online:
            print(f"  🟢 {ip}")
    else:
        print(f"🔍 Scanning network: {scanner.network_range}")
        print("This may take a few minutes...\n")

        def on_device(ip: str, fp: dict):
            print(f"  🟢 {ip:<15} {fp.get('os_guess', 'Unknown'):<15} "
                  f"{fp.get('vendor', 'Unknown'):<15} Ports: {len(fp.get('open_ports', []))}")

        results = scanner.scan_network(callback=on_device)

        print(f"\n{'='*60}")
        print(f"✓ Scan Complete!")
        print(f"  Network: {scanner.network_range}")
        print(f"  Devices Found: {len(results)}")
        print(f"{'='*60}\n")

        if results:
            print("Detailed Results:")
            for ip, fp in results.items():
                print(f"\n📱 {ip}")
                print(f"   Status: {fp['status']}")
                print(f"   OS: {fp.get('os_guess', 'Unknown')}")
                print(f"   Vendor: {fp.get('vendor', 'Unknown')}")
                print(f"   MAC: {fp.get('mac', 'N/A')}")
                print(f"   Response Time: {fp.get('response_time', 'N/A')}ms")
                if fp.get('open_ports'):
                    print(f"   Open Ports: {', '.join(map(str, fp['open_ports']))}")

        if args.output:
            scanner.export_results(args.output)
            print(f"\n💾 Results exported to: {args.output}")

    return 0


def handle_monitor(args) -> int:
    """Handle monitor command"""
    scanner = LANScanner(network_range=args.network)
    monitor = scanner.monitor

    print("🛡️ Starting continuous network monitoring...")
    print(f"   Network: {scanner.network_range}")
    print(f"   Interval: {args.interval}s")
    if args.duration:
        print(f"   Duration: {args.duration} minutes")
    print("   Press Ctrl+C to stop\n")

    import time
    start_time = time.time()
    scan_count = 0

    try:
        while True:
            scan_count += 1
            print(f"[{scan_count}] Scanning...", end=" ")

            results = scanner.scan_network()
            print(f"Found {len(results)} devices")

            # Check for changes
            changes = scanner.get_device_changes()
            if changes:
                print("\n⚠️ Changes detected:")
                for ip, change_list in changes.items():
                    for change in change_list:
                        print(f"   {ip}: {change}")

            # Check alerts
            alerts = monitor.get_alerts(since=start_time)
            if alerts:
                print(f"\n🚨 {len(alerts)} new alerts!")
                for alert in alerts:
                    print(f"   [{alert['type']}] {alert['source']}: {alert['message']}")

            # Check duration
            if args.duration:
                elapsed = (time.time() - start_time) / 60
                if elapsed >= args.duration:
                    print(f"\n✓ Monitoring complete ({args.duration} minutes)")
                    break

            time.sleep(args.interval)

    except KeyboardInterrupt:
        print("\n\n🛑 Monitoring stopped by user")

    print(f"\n📊 Summary:")
    print(f"   Total scans: {scan_count}")
    print(f"   Devices found: {len(scanner.scan_results)}")
    print(f"   Total alerts: {len(monitor.get_alerts())}")

    return 0


def handle_detect(args) -> int:
    """Handle presence detection command"""
    analyzer = RSSIAnalyzer(window_size=args.window, threshold=args.threshold)

    print("👤 Wi-Fi Presence Detection Mode")
    print(f"   Window: {args.window} samples")
    print(f"   Threshold: {args.threshold}")
    print("   Press Ctrl+C to stop\n")

    import random
    import time

    try:
        while True:
            # In real implementation, this would read from Wi-Fi interface
            # Here we simulate RSSI values for demonstration
            rssi = -50 + random.gauss(0, 3)

            presence = analyzer.add_sample(rssi)
            stats = analyzer.get_stats()

            if stats:
                status = "🚨 PRESENCE" if presence else "✓ Clear"
                duration = stats.get('presence_duration', 0)
                dur_str = f" ({duration:.1f}s)" if duration else ""
                print(f"RSSI: {stats['mean_rssi']:6.1f}dBm | "
                      f"Std: {stats['std_dev']:4.2f} | "
                      f"Status: {status}{dur_str}", end="\r")

            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\n🛑 Detection stopped")

    return 0


def handle_export(args) -> int:
    """Handle export command"""
    scanner = LANScanner(network_range=args.network)

    if not scanner.scan_results:
        print("No scan data available. Run 'wifiguard scan' first.")
        return 1

    if args.format == "json":
        scanner.export_results(args.output)
    else:
        # CSV export
        import csv
        with open(args.output, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["IP", "Status", "OS", "Vendor", "MAC", "Response Time", "Open Ports"])
            for ip, fp in scanner.scan_results.items():
                writer.writerow([
                    ip,
                    fp.get("status", ""),
                    fp.get("os_guess", ""),
                    fp.get("vendor", ""),
                    fp.get("mac", ""),
                    fp.get("response_time", ""),
                    ", ".join(map(str, fp.get("open_ports", [])))
                ])

    print(f"💾 Exported to: {args.output}")
    return 0


def handle_alerts(args) -> int:
    """Handle alerts command"""
    scanner = LANScanner(network_range=args.network)
    monitor = scanner.monitor

    if args.clear:
        monitor.alert_history.clear()
        print("✓ Alert history cleared")
        return 0

    alerts = monitor.get_alerts()

    if not alerts:
        print("✓ No security alerts")
        return 0

    print(f"🚨 Security Alerts ({len(alerts)} total)\n")

    for alert in alerts:
        print(f"[{alert['type']}] {alert['timestamp']}")
        print(f"  Source: {alert['source']}")
        print(f"  Message: {alert['message']}")
        print()

    return 0


def main(args: Optional[list] = None) -> int:
    """Main entry point"""
    parser = create_parser()
    parsed = parser.parse_args(args)

    # No command - launch TUI
    if not parsed.command:
        dashboard = TUIDashboard()
        if parsed.network:
            dashboard.scanner.network_range = parsed.network
        dashboard.run()
        return 0

    # Dispatch commands
    commands = {
        "scan": handle_scan,
        "monitor": handle_monitor,
        "detect": handle_detect,
        "export": handle_export,
        "alerts": handle_alerts,
    }

    handler = commands.get(parsed.command)
    if handler:
        return handler(parsed)

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
