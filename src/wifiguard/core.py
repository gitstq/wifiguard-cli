"""
WiFiGuard Core Engine
Core signal processing and device detection algorithms
"""

import socket
import struct
import subprocess
import platform
import time
import json
import os
from collections import defaultdict, deque
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Set


class RSSIAnalyzer:
    """Wi-Fi RSSI signal fluctuation analyzer for human presence detection"""

    def __init__(self, window_size: int = 30, threshold: float = 3.0):
        self.window_size = window_size
        self.threshold = threshold
        self.rssi_history = deque(maxlen=window_size)
        self.baseline = None
        self.presence_state = False
        self.presence_start = None

    def add_sample(self, rssi: float) -> bool:
        """Add RSSI sample and return presence detection result"""
        self.rssi_history.append(rssi)

        if len(self.rssi_history) < self.window_size:
            return False

        if self.baseline is None:
            self.baseline = sum(self.rssi_history) / len(self.rssi_history)

        current_mean = sum(self.rssi_history) / len(self.rssi_history)
        variance = sum((x - current_mean) ** 2 for x in self.rssi_history) / len(self.rssi_history)
        std_dev = variance ** 0.5

        # Detect presence by high variance (signal fluctuation) rather than mean shift
        presence_detected = std_dev > self.threshold

        if presence_detected and not self.presence_state:
            self.presence_state = True
            self.presence_start = datetime.now()
        elif not presence_detected and self.presence_state:
            self.presence_state = False
            self.presence_start = None

        self.baseline = current_mean * 0.9 + self.baseline * 0.1
        return presence_detected

    def get_presence_duration(self) -> Optional[float]:
        """Get current presence duration in seconds"""
        if self.presence_state and self.presence_start:
            return (datetime.now() - self.presence_start).total_seconds()
        return None

    def get_stats(self) -> Dict:
        """Get current analysis statistics"""
        if not self.rssi_history:
            return {}
        mean = sum(self.rssi_history) / len(self.rssi_history)
        variance = sum((x - mean) ** 2 for x in self.rssi_history) / len(self.rssi_history)
        return {
            "mean_rssi": round(mean, 2),
            "std_dev": round(variance ** 0.5, 2),
            "samples": len(self.rssi_history),
            "presence_detected": self.presence_state,
            "presence_duration": self.get_presence_duration()
        }


class DeviceFingerprinter:
    """LAN device fingerprinting engine"""

    COMMON_PORTS = {
        22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 80: "HTTP",
        110: "POP3", 143: "IMAP", 443: "HTTPS", 445: "SMB",
        3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 8080: "HTTP-Alt"
    }

    def __init__(self):
        self.devices = {}
        self.fingerprints = {}

    def scan_device(self, ip: str, timeout: float = 1.0) -> Dict:
        """Scan a single device and return fingerprint"""
        fingerprint = {
            "ip": ip,
            "open_ports": [],
            "services": {},
            "response_time": None,
            "os_guess": "Unknown",
            "first_seen": datetime.now().isoformat(),
            "last_seen": datetime.now().isoformat()
        }

        # ICMP ping test
        start = time.time()
        if self._ping_host(ip):
            fingerprint["response_time"] = round((time.time() - start) * 1000, 2)
            fingerprint["status"] = "online"
        else:
            fingerprint["status"] = "offline"
            return fingerprint

        # Port scan common ports
        for port, service in self.COMMON_PORTS.items():
            if self._check_port(ip, port, timeout):
                fingerprint["open_ports"].append(port)
                fingerprint["services"][port] = service

        # OS fingerprinting based on TTL
        ttl = self._get_ttl(ip)
        if ttl:
            fingerprint["ttl"] = ttl
            fingerprint["os_guess"] = self._guess_os(ttl)

        # MAC address lookup
        mac = self._get_mac_address(ip)
        if mac:
            fingerprint["mac"] = mac
            fingerprint["vendor"] = self._lookup_vendor(mac)

        self.fingerprints[ip] = fingerprint
        return fingerprint

    def _ping_host(self, ip: str) -> bool:
        """Ping a host to check if it's online"""
        system = platform.system().lower()
        param = "-n" if system == "windows" else "-c"
        timeout_flag = "-w" if system == "windows" else "-W"
        try:
            result = subprocess.run(
                ["ping", param, "1", timeout_flag, "1", ip],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=3
            )
            return result.returncode == 0
        except Exception:
            return False

    def _check_port(self, ip: str, port: int, timeout: float) -> bool:
        """Check if a port is open"""
        try:
            with socket.create_connection((ip, port), timeout=timeout):
                return True
        except (socket.timeout, ConnectionRefusedError, OSError):
            return False

    def _get_ttl(self, ip: str) -> Optional[int]:
        """Get TTL from ping response for OS fingerprinting"""
        system = platform.system().lower()
        param = "-n" if system == "windows" else "-c"
        try:
            result = subprocess.run(
                ["ping", param, "1", ip],
                capture_output=True,
                text=True,
                timeout=3
            )
            output = result.stdout.lower()
            if "ttl=" in output:
                ttl_str = output.split("ttl=")[1].split()[0]
                return int(ttl_str)
            elif "ttl=" in result.stderr.lower():
                ttl_str = result.stderr.lower().split("ttl=")[1].split()[0]
                return int(ttl_str)
        except Exception:
            pass
        return None

    def _guess_os(self, ttl: int) -> str:
        """Guess OS based on TTL value"""
        if ttl <= 64:
            return "Linux/Unix"
        elif ttl <= 128:
            return "Windows"
        elif ttl <= 255:
            return "Cisco/Network"
        return "Unknown"

    def _get_mac_address(self, ip: str) -> Optional[str]:
        """Get MAC address from ARP table"""
        try:
            if platform.system().lower() == "windows":
                result = subprocess.run(["arp", "-a", ip], capture_output=True, text=True, timeout=3)
            else:
                result = subprocess.run(["ip", "neigh", "show", ip], capture_output=True, text=True, timeout=3)
                if not result.stdout.strip():
                    result = subprocess.run(["arp", "-n", ip], capture_output=True, text=True, timeout=3)

            output = result.stdout
            import re
            mac_pattern = r"([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})"
            match = re.search(mac_pattern, output)
            if match:
                return match.group(0)
        except Exception:
            pass
        return None

    def _lookup_vendor(self, mac: str) -> str:
        """Lookup vendor from MAC OUI (simplified)"""
        oui = mac.replace(":", "-").upper()[:8]
        vendors = {
            "00-50-56": "VMware", "08-00-27": "VirtualBox", "52-54-00": "QEMU/KVM",
            "B8-27-EB": "Raspberry Pi", "DC-A6-32": "Raspberry Pi",
            "00-17-88": "Philips Hue", "18-B4-30": "Nest/Google",
            "64-69-4E": "Amazon", "A4-DA-32": "Xiaomi", "AC-DE-48": "Apple",
            "3C-5A-B4": "Google", "00-1A-11": "Google", "F0-72-8C": "Samsung"
        }
        return vendors.get(oui, "Unknown")

    def compare_fingerprint(self, ip: str, new_fingerprint: Dict) -> List[str]:
        """Compare new fingerprint with stored one and return changes"""
        if ip not in self.fingerprints:
            return ["New device detected"]

        old = self.fingerprints[ip]
        changes = []

        old_ports = set(old.get("open_ports", []))
        new_ports = set(new_fingerprint.get("open_ports", []))

        if old_ports != new_ports:
            added = new_ports - old_ports
            removed = old_ports - new_ports
            if added:
                changes.append(f"New open ports: {added}")
            if removed:
                changes.append(f"Closed ports: {removed}")

        if old.get("os_guess") != new_fingerprint.get("os_guess"):
            changes.append(f"OS changed: {old.get('os_guess')} -> {new_fingerprint.get('os_guess')}")

        if old.get("status") != new_fingerprint.get("status"):
            changes.append(f"Status changed: {old.get('status')} -> {new_fingerprint.get('status')}")

        return changes


class NetworkMonitor:
    """Network anomaly detection monitor"""

    def __init__(self, alert_threshold: int = 5):
        self.alert_threshold = alert_threshold
        self.connection_log = defaultdict(list)
        self.alert_history = []
        self.baseline_traffic = {}

    def log_connection(self, src_ip: str, dst_ip: str, port: int, timestamp: Optional[float] = None):
        """Log a network connection"""
        if timestamp is None:
            timestamp = time.time()
        self.connection_log[src_ip].append({
            "dst": dst_ip,
            "port": port,
            "time": timestamp
        })

    def detect_port_scan(self, src_ip: str, time_window: int = 60) -> bool:
        """Detect if a source IP is performing port scanning"""
        if src_ip not in self.connection_log:
            return False

        now = time.time()
        recent = [c for c in self.connection_log[src_ip] if now - c["time"] < time_window]
        unique_ports = len(set(c["port"] for c in recent))
        unique_targets = len(set(c["dst"] for c in recent))

        is_scan = unique_ports > self.alert_threshold or unique_targets > self.alert_threshold
        if is_scan:
            self._add_alert("PORT_SCAN", src_ip, f"Scanned {unique_ports} ports on {unique_targets} targets")
        return is_scan

    def detect_unusual_hours(self, ip: str, allowed_hours: Tuple[int, int] = (6, 23)) -> bool:
        """Detect connections outside allowed hours"""
        hour = datetime.now().hour
        if not (allowed_hours[0] <= hour <= allowed_hours[1]):
            self._add_alert("UNUSUAL_HOURS", ip, f"Activity at {hour}:00 (outside {allowed_hours[0]}-{allowed_hours[1]})")
            return True
        return False

    def detect_new_device(self, ip: str, known_devices: Set[str]) -> bool:
        """Detect new/unauthorized devices"""
        if ip not in known_devices:
            self._add_alert("NEW_DEVICE", ip, "Unauthorized device detected on network")
            return True
        return False

    def _add_alert(self, alert_type: str, source: str, message: str):
        """Add an alert to history"""
        alert = {
            "type": alert_type,
            "source": source,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        self.alert_history.append(alert)

    def get_alerts(self, since: Optional[float] = None) -> List[Dict]:
        """Get alerts, optionally filtered by time"""
        if since is None:
            return self.alert_history
        return [a for a in self.alert_history if datetime.fromisoformat(a["timestamp"]).timestamp() > since]

    def get_stats(self) -> Dict:
        """Get monitoring statistics"""
        return {
            "total_alerts": len(self.alert_history),
            "alert_types": defaultdict(int),
            "monitored_ips": len(self.connection_log)
        }
