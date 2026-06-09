"""
WiFiGuard Core Module Tests
"""

import unittest
import time
from wifiguard.core import RSSIAnalyzer, DeviceFingerprinter, NetworkMonitor


class TestRSSIAnalyzer(unittest.TestCase):
    """Test RSSIAnalyzer class"""

    def setUp(self):
        self.analyzer = RSSIAnalyzer(window_size=10, threshold=2.0)

    def test_initial_state(self):
        """Test initial state"""
        self.assertFalse(self.analyzer.presence_state)
        self.assertIsNone(self.analyzer.baseline)
        self.assertEqual(len(self.analyzer.rssi_history), 0)

    def test_add_samples_no_presence(self):
        """Test adding stable RSSI samples"""
        for _ in range(15):
            result = self.analyzer.add_sample(-50.0)

        self.assertFalse(result)
        self.assertIsNotNone(self.analyzer.baseline)

    def test_presence_detection(self):
        """Test presence detection with fluctuating signal"""
        # Use a lower threshold for testing
        self.analyzer.threshold = 0.5

        # Fill window with stable values
        for _ in range(10):
            self.analyzer.add_sample(-50.0)

        # Add fluctuating values with larger variance
        presence_detected = False
        for i in range(30):
            if i % 2 == 0:
                result = self.analyzer.add_sample(-20.0)
            else:
                result = self.analyzer.add_sample(-80.0)
            if result:
                presence_detected = True

        self.assertTrue(presence_detected)

    def test_get_stats(self):
        """Test statistics calculation"""
        for i in range(15):
            self.analyzer.add_sample(-50.0 + i * 0.1)

        stats = self.analyzer.get_stats()
        self.assertIn("mean_rssi", stats)
        self.assertIn("std_dev", stats)
        self.assertIn("samples", stats)
        self.assertEqual(stats["samples"], 10)


class TestDeviceFingerprinter(unittest.TestCase):
    """Test DeviceFingerprinter class"""

    def setUp(self):
        self.fp = DeviceFingerprinter()

    def test_guess_os_linux(self):
        """Test OS guessing for Linux TTL"""
        self.assertEqual(self.fp._guess_os(64), "Linux/Unix")
        self.assertEqual(self.fp._guess_os(50), "Linux/Unix")

    def test_guess_os_windows(self):
        """Test OS guessing for Windows TTL"""
        self.assertEqual(self.fp._guess_os(128), "Windows")
        self.assertEqual(self.fp._guess_os(100), "Windows")

    def test_guess_os_unknown(self):
        """Test OS guessing for unknown TTL"""
        self.assertEqual(self.fp._guess_os(300), "Unknown")

    def test_lookup_vendor(self):
        """Test vendor lookup"""
        self.assertEqual(self.fp._lookup_vendor("B8-27-EB-00-00-00"), "Raspberry Pi")
        self.assertEqual(self.fp._lookup_vendor("00-00-00-00-00-00"), "Unknown")

    def test_compare_fingerprint_new_device(self):
        """Test fingerprint comparison for new device"""
        new_fp = {"status": "online", "open_ports": [22, 80]}
        changes = self.fp.compare_fingerprint("192.168.1.1", new_fp)
        self.assertEqual(changes, ["New device detected"])


class TestNetworkMonitor(unittest.TestCase):
    """Test NetworkMonitor class"""

    def setUp(self):
        self.monitor = NetworkMonitor(alert_threshold=3)

    def test_log_connection(self):
        """Test connection logging"""
        self.monitor.log_connection("192.168.1.1", "10.0.0.1", 80)
        self.assertEqual(len(self.monitor.connection_log["192.168.1.1"]), 1)

    def test_detect_port_scan(self):
        """Test port scan detection"""
        src_ip = "192.168.1.100"
        for port in range(10):
            self.monitor.log_connection(src_ip, "192.168.1.1", port)

        result = self.monitor.detect_port_scan(src_ip)
        self.assertTrue(result)
        self.assertTrue(any(a["type"] == "PORT_SCAN" for a in self.monitor.alert_history))

    def test_detect_unusual_hours(self):
        """Test unusual hours detection"""
        result = self.monitor.detect_unusual_hours("192.168.1.1", allowed_hours=(1, 2))
        self.assertTrue(result)

    def test_detect_new_device(self):
        """Test new device detection"""
        result = self.monitor.detect_new_device("192.168.1.99", {"192.168.1.1"})
        self.assertTrue(result)

    def test_get_alerts(self):
        """Test alert retrieval"""
        self.monitor._add_alert("TEST", "192.168.1.1", "Test alert")
        alerts = self.monitor.get_alerts()
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["type"], "TEST")


if __name__ == "__main__":
    unittest.main()
