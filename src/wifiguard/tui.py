"""
WiFiGuard Terminal User Interface
Interactive TUI dashboard for real-time monitoring
"""

import os
import sys
import time
import threading
from datetime import datetime
from typing import Optional, List, Dict

from .core import RSSIAnalyzer, DeviceFingerprinter, NetworkMonitor
from .scanner import LANScanner


class Colors:
    """Terminal color codes"""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"


class TUIDashboard:
    """Terminal UI Dashboard"""

    def __init__(self):
        self.scanner = LANScanner()
        self.rssi_analyzer = RSSIAnalyzer()
        self.running = False
        self.selected_menu = 0
        self.menu_items = [
            "Network Scan",
            "Device List",
            "Presence Detection",
            "Security Alerts",
            "Settings"
        ]
        self.scan_results = {}
        self.alerts = []
        self.presence_log = []

    def clear(self):
        """Clear terminal screen"""
        os.system("cls" if os.name == "nt" else "clear")

    def print_header(self):
        """Print application header"""
        print(f"{Colors.CYAN}{Colors.BOLD}")
        print("╔══════════════════════════════════════════════════════════════╗")
        print("║     🛡️  WiFiGuard-CLI - LAN Security Monitoring Engine      ║")
        print("║     Zero-Dependency | Privacy-First | Real-Time Detection   ║")
        print("╚══════════════════════════════════════════════════════════════╝")
        print(f"{Colors.RESET}")

    def print_menu(self):
        """Print main menu"""
        print(f"\n{Colors.BOLD}📋 Main Menu:{Colors.RESET}\n")
        for i, item in enumerate(self.menu_items):
            prefix = f"{Colors.GREEN}▶{Colors.RESET}" if i == self.selected_menu else " "
            color = Colors.CYAN if i == self.selected_menu else Colors.WHITE
            icons = ["🔍", "📱", "👤", "🚨", "⚙️"]
            print(f"  {prefix} {color}{icons[i]} {item}{Colors.RESET}")
        print(f"\n  {Colors.YELLOW}Use ↑↓ to navigate, Enter to select, 'q' to quit{Colors.RESET}")

    def print_network_scan(self):
        """Network scan interface"""
        self.clear()
        self.print_header()
        print(f"{Colors.BOLD}🔍 Network Scan{Colors.RESET}\n")
        print(f"Target Network: {Colors.CYAN}{self.scanner.network_range}{Colors.RESET}")
        print(f"\n{Colors.YELLOW}Scanning...{Colors.RESET}")

        def on_device_found(ip: str, fingerprint: Dict):
            status_color = Colors.GREEN if fingerprint["status"] == "online" else Colors.RED
            print(f"  {status_color}●{Colors.RESET} {ip:<15} {fingerprint.get('os_guess', 'Unknown'):<15} "
                  f"Ports: {len(fingerprint.get('open_ports', []))}")

        results = self.scanner.scan_network(callback=on_device_found)

        print(f"\n{Colors.GREEN}✓ Scan Complete!{Colors.RESET}")
        print(f"Devices Found: {Colors.BOLD}{len(results)}{Colors.RESET}")

        if results:
            print(f"\n{Colors.BOLD}Online Devices:{Colors.RESET}")
            for ip, fp in results.items():
                mac = fp.get('mac', 'N/A')
                vendor = fp.get('vendor', 'Unknown')
                os_guess = fp.get('os_guess', 'Unknown')
                ports = fp.get('open_ports', [])
                print(f"  {Colors.GREEN}●{Colors.RESET} {Colors.BOLD}{ip}{Colors.RESET}")
                print(f"    MAC: {mac} | Vendor: {vendor}")
                print(f"    OS: {os_guess} | Open Ports: {', '.join(map(str, ports)) if ports else 'None'}")

        input(f"\n{Colors.YELLOW}Press Enter to continue...{Colors.RESET}")

    def print_device_list(self):
        """Display discovered devices"""
        self.clear()
        self.print_header()
        print(f"{Colors.BOLD}📱 Device Inventory{Colors.RESET}\n")

        if not self.scanner.scan_results:
            print(f"{Colors.YELLOW}No scan data. Run Network Scan first.{Colors.RESET}")
        else:
            print(f"Total Devices: {Colors.BOLD}{len(self.scanner.scan_results)}{Colors.RESET}\n")

            for ip, fp in sorted(self.scanner.scan_results.items()):
                status_icon = "🟢" if fp["status"] == "online" else "🔴"
                print(f"{status_icon} {Colors.BOLD}{ip}{Colors.RESET}")
                print(f"   MAC: {fp.get('mac', 'N/A')}")
                print(f"   Vendor: {fp.get('vendor', 'Unknown')}")
                print(f"   OS: {fp.get('os_guess', 'Unknown')}")
                print(f"   Response: {fp.get('response_time', 'N/A')}ms")
                print(f"   Open Ports: {', '.join(map(str, fp.get('open_ports', []))) or 'None'}")
                print(f"   First Seen: {fp.get('first_seen', 'N/A')}")
                print()

        input(f"{Colors.YELLOW}Press Enter to continue...{Colors.RESET}")

    def print_presence_detection(self):
        """Wi-Fi presence detection interface"""
        self.clear()
        self.print_header()
        print(f"{Colors.BOLD}👤 Wi-Fi Presence Detection{Colors.RESET}\n")
        print(f"{Colors.YELLOW}Monitoring RSSI fluctuations for human presence...{Colors.RESET}")
        print(f"{Colors.CYAN}Press Ctrl+C to stop{Colors.RESET}\n")

        try:
            while True:
                # Simulate RSSI reading (in real implementation, would read from Wi-Fi interface)
                import random
                rssi = -50 + random.gauss(0, 5)

                presence = self.rssi_analyzer.add_sample(rssi)
                stats = self.rssi_analyzer.get_stats()

                self.clear()
                self.print_header()
                print(f"{Colors.BOLD}👤 Wi-Fi Presence Detection{Colors.RESET}\n")

                if stats:
                    print(f"Signal Strength: {Colors.BOLD}{stats.get('mean_rssi', 0):.1f} dBm{Colors.RESET}")
                    print(f"Fluctuation: {Colors.BOLD}{stats.get('std_dev', 0):.2f}{Colors.RESET}")

                    if presence:
                        duration = stats.get('presence_duration', 0)
                        print(f"\n{Colors.BG_RED}{Colors.WHITE} 🚨 PRESENCE DETECTED {Colors.RESET}")
                        print(f"Duration: {duration:.1f}s" if duration else "")
                    else:
                        print(f"\n{Colors.BG_GREEN}{Colors.WHITE} ✓ No Presence {Colors.RESET}")

                time.sleep(1)

        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}Monitoring stopped.{Colors.RESET}")
            input(f"Press Enter to continue...")

    def print_security_alerts(self):
        """Display security alerts"""
        self.clear()
        self.print_header()
        print(f"{Colors.BOLD}🚨 Security Alerts{Colors.RESET}\n")

        alerts = self.scanner.monitor.get_alerts()

        if not alerts:
            print(f"{Colors.GREEN}✓ No security alerts detected.{Colors.RESET}")
        else:
            print(f"Total Alerts: {Colors.BOLD}{len(alerts)}{Colors.RESET}\n")

            for alert in alerts[-20:]:  # Show last 20
                alert_icons = {
                    "PORT_SCAN": "🔍",
                    "UNUSUAL_HOURS": "🌙",
                    "NEW_DEVICE": "📱"
                }
                icon = alert_icons.get(alert["type"], "⚠️")
                print(f"{icon} {Colors.RED}{Colors.BOLD}[{alert['type']}]{Colors.RESET}")
                print(f"   Source: {alert['source']}")
                print(f"   Message: {alert['message']}")
                print(f"   Time: {alert['timestamp']}")
                print()

        input(f"{Colors.YELLOW}Press Enter to continue...{Colors.RESET}")

    def print_settings(self):
        """Settings interface"""
        self.clear()
        self.print_header()
        print(f"{Colors.BOLD}⚙️ Settings{Colors.RESET}\n")
        print(f"Network Range: {Colors.CYAN}{self.scanner.network_range}{Colors.RESET}")
        print(f"Alert Threshold: {Colors.CYAN}{self.scanner.monitor.alert_threshold}{Colors.RESET}")
        print(f"RSSI Window: {Colors.CYAN}{self.rssi_analyzer.window_size}{Colors.RESET}")
        print(f"RSSI Threshold: {Colors.CYAN}{self.rssi_analyzer.threshold}{Colors.RESET}")
        print(f"\n{Colors.YELLOW}Settings are configured via command-line arguments.{Colors.RESET}")
        input(f"\nPress Enter to continue...")

    def run(self):
        """Run TUI main loop"""
        self.running = True

        while self.running:
            self.clear()
            self.print_header()
            self.print_menu()

            try:
                import tty
                import termios
                import select

                fd = sys.stdin.fileno()
                old_settings = termios.tcgetattr(fd)
                tty.setraw(fd)

                while True:
                    if select.select([sys.stdin], [], [], 0.1)[0]:
                        char = sys.stdin.read(1)

                        if char == "q" or char == "\x03":
                            self.running = False
                            break
                        elif char == "\x1b":
                            next_char = sys.stdin.read(1)
                            if next_char == "[":
                                arrow = sys.stdin.read(1)
                                if arrow == "A":
                                    self.selected_menu = max(0, self.selected_menu - 1)
                                elif arrow == "B":
                                    self.selected_menu = min(len(self.menu_items) - 1, self.selected_menu + 1)
                                self.clear()
                                self.print_header()
                                self.print_menu()
                        elif char in ["\r", "\n"]:
                            break

                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

            except (ImportError, AttributeError):
                # Windows or non-TTY fallback
                choice = input(f"\n{Colors.CYAN}Enter choice (1-{len(self.menu_items)}, q=quit): {Colors.RESET}")
                if choice.lower() == "q":
                    self.running = False
                    continue
                try:
                    self.selected_menu = int(choice) - 1
                    if not (0 <= self.selected_menu < len(self.menu_items)):
                        continue
                except ValueError:
                    continue

            if not self.running:
                break

            # Execute selected action
            actions = [
                self.print_network_scan,
                self.print_device_list,
                self.print_presence_detection,
                self.print_security_alerts,
                self.print_settings
            ]
            actions[self.selected_menu]()

        self.clear()
        print(f"{Colors.GREEN}Thanks for using WiFiGuard-CLI! 👋{Colors.RESET}\n")
