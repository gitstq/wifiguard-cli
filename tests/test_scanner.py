"""
WiFiGuard Scanner Module Tests
"""

import unittest
import os
import json
import tempfile
from wifiguard.scanner import LANScanner


class TestLANScanner(unittest.TestCase):
    """Test LANScanner class"""

    def setUp(self):
        self.scanner = LANScanner(network_range="127.0.0.1/32")

    def test_detect_network(self):
        """Test network auto-detection"""
        network = self.scanner._detect_network()
        self.assertIn("/", network)
        parts = network.split("/")
        self.assertEqual(len(parts), 2)

    def test_parse_network_single(self):
        """Test parsing single IP"""
        ips = self.scanner._parse_network("192.168.1.1")
        self.assertEqual(ips, ["192.168.1.1"])

    def test_parse_network_cidr(self):
        """Test parsing CIDR notation"""
        ips = self.scanner._parse_network("192.168.1.0/30")
        self.assertEqual(len(ips), 2)
        self.assertIn("192.168.1.1", ips)
        self.assertIn("192.168.1.2", ips)

    def test_scan_device_localhost(self):
        """Test scanning localhost"""
        result = self.scanner.fingerprinter.scan_device("127.0.0.1")
        self.assertIn("ip", result)
        self.assertEqual(result["ip"], "127.0.0.1")
        self.assertIn("status", result)

    def test_export_results(self):
        """Test result export"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_path = f.name

        try:
            self.scanner.scan_results = {
                "192.168.1.1": {
                    "ip": "192.168.1.1",
                    "status": "online",
                    "os_guess": "Linux/Unix"
                }
            }
            self.scanner.export_results(temp_path)

            with open(temp_path, 'r') as f:
                data = json.load(f)

            self.assertIn("scan_time", data)
            self.assertIn("devices", data)
            self.assertEqual(data["devices_found"], 1)
        finally:
            os.unlink(temp_path)


if __name__ == "__main__":
    unittest.main()
