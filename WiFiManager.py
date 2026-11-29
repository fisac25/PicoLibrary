"""
# WiFiManager.py
# Manages WiFi connectivity for the IoT CRM device using PicoLibrary's Net class.
# Author: fisac25
"""

from Log import *


class WiFiManager:
    """
    Manages WiFi station connectivity on the Raspberry Pi Pico 2W by wrapping
    `Net` from `PicoLibrary`.
    """

    def __init__(self, ssid, password=None, net=None):
        """
        Initialize WiFiManager with network credentials.

        Parameters:
        ----------
        ssid : str
            WiFi network name (SSID).
        password : str, optional
            WiFi password, or None for open networks (default: None).
        net : Net, optional
            Existing Net instance for dependency injection/testing (default: None).

        Examples:
        ---------
        1. wifi = WiFiManager("MyHotspot", "secret123")
        2. connected = wifi.connect()
        """
        self.ssid = ssid
        self.password = password
        self.wlan = None
        self._net = net
        self._connected = False

    def _ensure_net(self):
        """Lazily instantiate PicoLibrary Net when available."""
        if self._net is None:
            from Net import Net
            self._net = Net()
        return self._net

    def connect(self):
        """
        Connect to the configured WiFi network.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. ok = wifi.connect()
        """
        Log.i(f"WiFiManager: connect() -> SSID '{self.ssid}'")
        try:
            net = self._ensure_net()
            net.connect(self.ssid, self.password)
            self.wlan = getattr(net, "_sta", None)
            self._connected = net.isConnected()
            if self._connected:
                Log.i(f"WiFiManager: connected (IP: {net.getLocalIp()})")
            return self._connected
        except Exception as e:
            Log.e(f"WiFiManager: connection failed ({e})")
            self._connected = False
            return False

    def isConnected(self):
        """
        Check whether WiFi is currently connected.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. if wifi.isConnected(): ...
        """
        if self._net is not None:
            self._connected = self._net.isConnected()
        return self._connected

    # Alias matching capitalized method name in class diagram
    IsConnected = isConnected

    def getNet(self):
        """
        Return the underlying Net instance if initialized.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. net = wifi.getNet()
        """
        return self._net


if __name__ == "__main__":
    class MockNet:
        def __init__(self):
            self._sta = "mock_wlan"
            self._ok = False

        def connect(self, ssid, password=None):
            self._ok = True

        def isConnected(self):
            return self._ok

        def getLocalIp(self):
            return "192.168.1.50"

    wifi = WiFiManager("TestHotspot", "pass123", net=MockNet())
    assert not wifi.isConnected()
    assert wifi.connect() is True
    assert wifi.isConnected() is True
    assert wifi.IsConnected() is True
    assert wifi.wlan == "mock_wlan"

    Log.i("Testing complete - WiFiManager checks passed")
