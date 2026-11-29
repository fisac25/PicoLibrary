"""
# Customer.py
# Represents a CRM Customer record retrieved from the Oracle REST API.
# Author: fisac25
"""

from Log import *


class Customer:
    """
    Domain model representing a **Customer** entity in the IoT CRM system.

    Attributes match the Oracle APEX/ORDS customer schema and class diagram.
    """

    def __init__(self, id="", customer_name="", category="",
                 category_description="", geography_name="", type=""):
        """
        Initialize a Customer instance.

        Parameters:
        ----------
        id : str
            Unique customer identifier.
        customer_name : str, optional
            Display name of the customer/company (default: "").
        category : str, optional
            Customer category code (default: "").
        category_description : str, optional
            Human-readable category description (default: "").
        geography_name : str, optional
            Customer region or location name (default: "").
        type : str, optional
            Customer type classification (default: "").

        Examples:
        ---------
        1. c = Customer("101", "Acme Corp", "VIP", "Enterprise", "Miami", "B2B")
        2. c = Customer.from_dict({"id": 101, "customer_name": "Acme Corp"})
        """
        self.id = str(id)
        self.customer_name = customer_name or ""
        self.category = category or ""
        self.category_description = category_description or ""
        self.geography_name = geography_name or ""
        self.type = type or ""

    @classmethod
    def from_dict(cls, data):
        """
        Create a Customer from a JSON dictionary (handles lowercase or uppercase ORDS keys).

        Parameters:
        ----------
        data : dict
            JSON dictionary representing a customer row.

        Examples:
        ---------
        1. cust = Customer.from_dict(item)
        """
        def _val(key):
            return data.get(key) if key in data else data.get(key.upper(), "")

        return cls(
            id=_val("id") or _val("cust_id") or "",
            customer_name=_val("customer_name") or _val("name") or "",
            category=_val("category") or "",
            category_description=_val("category_description") or "",
            geography_name=_val("geography_name") or "",
            type=_val("type") or "",
        )

    def getId(self):
        """
        Return the customer ID as a string.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. cid = customer.getId()
        """
        return self.id

    def getName(self):
        """
        Return the customer's display name.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. name = customer.getName()
        """
        return self.customer_name


if __name__ == "__main__":
    c1 = Customer("1", "FIU Tech", "VIP", "University Partner", "Miami, FL", "Academic")
    assert c1.getId() == "1"
    assert c1.getName() == "FIU Tech"
    Log.i(f"Customer created: {c1.getId()} - {c1.getName()} ({c1.category})")

    c2 = Customer.from_dict({"ID": 42, "CUSTOMER_NAME": "Daniel Client", "GEOGRAPHY_NAME": "FL"})
    assert c2.getId() == "42"
    assert c2.getName() == "Daniel Client"
    Log.i(f"Customer from_dict: {c2.getId()} - {c2.getName()}")

    Log.i("Testing complete - Customer checks passed")
