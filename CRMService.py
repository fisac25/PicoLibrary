"""
# CRMService.py
# REST API client for retrieving Customer, Contact, and Activity records.
# Author: fisac25
"""

import json
from Log import *
from Customer import Customer
from Contact import Contact
from Activity import Activity


class CRMService:
    """
    Service layer responsible for communicating with the Oracle ORDS REST API
    and mapping JSON payloads into `Customer`, `Contact`, and `Activity` objects.
    """

    DEFAULT_BASE_URL = "https://iacademy.oracle.com/ords/ism6205/customer"

    def __init__(self, baseURL=DEFAULT_BASE_URL, wifi=None):
        """
        Initialize CRMService with the Oracle REST base URL.

        Parameters:
        ----------
        baseURL : str, optional
            Base URL for the customer REST endpoints (default: ism6205 URL).
        wifi : WiFiManager, optional
            Optional WiFiManager whose PicoLibrary Net instance handles HTTP GET (default: None).

        Examples:
        ---------
        1. svc = CRMService()
        2. svc = CRMService("https://iacademy.oracle.com/ords/ism6106/customer", wifi=wifi)
        """
        self.baseURL = baseURL.rstrip("/")
        self._wifi = wifi

    def _extract_items(self, data):
        """Normalize Oracle ORDS responses (dict with 'items' or raw list)."""
        if data is None:
            return []
        if isinstance(data, dict):
            if "items" in data and isinstance(data["items"], list):
                return data["items"]
            return [data]
        if isinstance(data, list):
            return data
        return []

    def request(self, endpoint):
        """
        Send an HTTP GET request to the given endpoint and return parsed JSON.

        Parameters:
        ----------
        endpoint : str
            Relative endpoint path (e.g., '/get_customers').

        Examples:
        ---------
        1. payload = service.request('/get_customers')
        """
        url = f"{self.baseURL}{endpoint}"
        Log.i(f"CRMService: GET {endpoint}")

        net = self._wifi.getNet() if self._wifi is not None else None
        if net is not None and hasattr(net, "getJson"):
            return net.getJson(url)

        # Fallback to urequests (MicroPython) or urllib (desktop testing)
        try:
            import urequests as requests
            resp = requests.get(url, timeout=30)
            data = resp.json()
            resp.close()
            return data
        except ImportError:
            try:
                import urllib.request
                with urllib.request.urlopen(url, timeout=15) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except Exception as e:
                Log.e(f"CRMService: request failed for {url} ({e})")
                return None
        except Exception as e:
            Log.e(f"CRMService: request failed for {url} ({e})")
            return None

    def getCustomers(self):
        """
        Fetch all customers from `/get_customers`.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. customers = service.getCustomers()
        """
        Log.i("CRMService: getCustomers()")
        data = self.request("/get_customers")
        return [Customer.from_dict(item) for item in self._extract_items(data)]

    def getContacts(self, id):
        """
        Fetch contacts for a specific customer ID from `/get_contacts/:id`.

        Parameters:
        ----------
        id : str
            Customer ID.

        Examples:
        ---------
        1. contacts = service.getContacts("101")
        """
        Log.i(f"CRMService: getContacts({id})")
        data = self.request(f"/get_contacts/{id}")
        return [Contact.from_dict(item) for item in self._extract_items(data)]

    def getActivities(self, id):
        """
        Fetch activities for a specific customer ID from `/get_activities/:id`.

        Parameters:
        ----------
        id : str
            Customer ID.

        Examples:
        ---------
        1. activities = service.getActivities("101")
        """
        Log.i(f"CRMService: getActivities({id})")
        data = self.request(f"/get_activities/{id}")
        return [Activity.from_dict(item) for item in self._extract_items(data)]


if __name__ == "__main__":
    class MockNet:
        def getJson(self, url):
            if url.endswith("/get_customers"):
                return {"items": [{"id": 1, "customer_name": "Daniel Corp", "category": "VIP"}]}
            if url.endswith("/get_contacts/1"):
                return {"items": [{"id": 10, "name": "Daniel", "title": "Architect"}]}
            if url.endswith("/get_activities/1"):
                return {"items": [{"id": 20, "activity_type": "Meeting", "name": "Demo", "activity_date": "2026-11-28"}]}
            return {"items": []}

    class MockWiFi:
        def getNet(self):
            return MockNet()

    svc = CRMService(wifi=MockWiFi())
    custs = svc.getCustomers()
    assert len(custs) == 1 and custs[0].getName() == "Daniel Corp"
    cts = svc.getContacts(custs[0].getId())
    assert len(cts) == 1 and cts[0].getName() == "Daniel"
    acts = svc.getActivities(custs[0].getId())
    assert len(acts) == 1 and acts[0].getName() == "Demo"

    Log.i("Testing complete - CRMService checks passed")
