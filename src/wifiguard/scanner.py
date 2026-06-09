"""
WiFiGuard Network Scanner
LAN discovery and continuous monitoring
"""

import socket
import struct
import subprocess
import platform
import time
import threading
from typing import Dict, List, Optional, Callable
from datetime import datetime

from .core import DeviceFingerprinter, NetworkMonitor


class LANScanner:
    """LAN device discovery scanner"""

    def __init__(self, network_range: Optional[str] = None):
        self.network_range = network_range or self._detect_network()
        self.fingerprinter = DeviceFingerprinter()
        self.monitor = NetworkMonitor()
        self.known_devices = set()
        self.scan_results = {}
        self._stop_event = threading.Event()
        self._scan_thread = None

    def _detect_network(self) -> str:
        """Auto-detect local network range"""
        try:
            hostname = socket.gethostname()
            local_ip = socket.getaddrinfo(hostname, None, socket.AF_INET)[0][4][0]
            parts = local_ip.split(".")
            return f"{parts[0]}.{parts[1]}.{parts[2]}.0/24"
        except Exception:
            return "192.168.1.0/24"

    def _parse_network(self, network: str) -> List[str]:
        """Parse CIDR notation to IP list"""
        if "/" not in network:
            return [network]

        ip, mask = network.split("/")
        mask = int(mask)
        ip_parts = list(map(int, ip.split(".")))
        ip_int = (ip_parts[0] << 24) | (ip_parts[1] << 16) | (ip_parts[2] << 8) | ip_parts[3]

        host_bits = 32 - mask
        network_int = ip_int & (~0 << host_bits)
        num_hosts = (1 << host_bits) - 2

        ips = []
        for i in range(1, num_hosts + 1):
            host_ip = network_int + i
            ips.append(f"{(host_ip >> 24) & 0xff}.{(host_ip >> 16) & 0xff}.{(host_ip >> 8) & 0xff}.{host_ip & 0xff}")

        return ips

    def scan_network(self, callback: Optional[Callable[[str, Dict], None]] = None) -> Dict[str, Dict]:
        """Scan entire network range"""
        ips = self._parse_network(self.network_range)
        results = {}

        for ip in ips:
            if self._stop_event.is_set():
                break

            fingerprint = self.fingerprinter.scan_device(ip)
            if fingerprint["status"] == "online":
                results[ip] = fingerprint
                self.known_devices.add(ip)

                # Check for new/unauthorized devices
                if len(self.known_devices) > len(results):
                    self.monitor.detect_new_device(ip, self.known_devices)

                if callback:
                    callback(ip, fingerprint)

        self.scan_results = results
        return results

    def quick_scan(self) -> List[str]:
        """Quick ping sweep to find online hosts"""
        ips = self._parse_network(self.network_range)
        online = []

        def ping_host(ip):
            if self.fingerprinter._ping_host(ip):
                online.append(ip)

        threads = []
        for ip in ips[:50]:  # Limit concurrent threads
            t = threading.Thread(target=ping_host, args=(ip,))
            t.start()
            threads.append(t)
            if len(threads) >= 20:
                for t in threads:
                    t.join(timeout=3)
                threads = []

        for t in threads:
            t.join(timeout=3)

        return online

    def start_monitoring(self, interval: int = 60):
        """Start continuous monitoring in background"""
        self._stop_event.clear()

        def monitor_loop():
            while not self._stop_event.is_set():
                self.scan_network()
                time.sleep(interval)

        self._scan_thread = threading.Thread(target=monitor_loop, daemon=True)
        self._scan_thread.start()

    def stop_monitoring(self):
        """Stop continuous monitoring"""
        self._stop_event.set()
        if self._scan_thread:
            self._scan_thread.join(timeout=5)

    def get_device_changes(self) -> Dict[str, List[str]]:
        """Get changes detected since last scan"""
        changes = {}
        for ip, fingerprint in self.scan_results.items():
            device_changes = self.fingerprinter.compare_fingerprint(ip, fingerprint)
            if device_changes:
                changes[ip] = device_changes
        return changes

    def export_results(self, filepath: str):
        """Export scan results to JSON"""
        import json
        data = {
            "scan_time": datetime.now().isoformat(),
            "network_range": self.network_range,
            "devices_found": len(self.scan_results),
            "devices": self.scan_results,
            "alerts": self.monitor.get_alerts()
        }
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)
