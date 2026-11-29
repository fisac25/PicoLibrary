"""
# Contact.py
# Represents a CRM Contact person associated with a Customer.
# Author: fisac25
"""

from Log import *


class Contact:
    """
    Domain model representing a **Contact** entity for a customer.

    Attributes match the Oracle APEX/ORDS contact schema and class diagram.
    """

    def __init__(self, id="", name="", title="", company="", phone="", contact_type=""):
        """
        Initialize a Contact instance.

        Parameters:
        ----------
        id : str
            Unique contact identifier.
        name : str, optional
            Contact full name (default: "").
        title : str, optional
            Contact job title or role (default: "").
        company : str, optional
            Associated company name (default: "").
        phone : str, optional
            Contact phone number (default: "").
        contact_type : str, optional
            Contact type classification (default: "").

        Examples:
        ---------
        1. ct = Contact("10", "Jane Doe", "CTO", "Acme Corp", "305-555-0100", "Primary")
        2. ct = Contact.from_dict({"id": 10, "name": "Jane Doe", "title": "CTO"})
        """
        self.id = str(id)
        self.name = name or ""
        self.title = title or ""
        self.company = company or ""
        self.phone = phone or ""
        self.contact_type = contact_type or ""

    @classmethod
    def from_dict(cls, data):
        """
        Create a Contact from a JSON dictionary (handles lowercase or uppercase ORDS keys).

        Parameters:
        ----------
        data : dict
            JSON dictionary representing a contact row.

        Examples:
        ---------
        1. contact = Contact.from_dict(item)
        """
        def _val(key):
            return data.get(key) if key in data else data.get(key.upper(), "")

        return cls(
            id=_val("id") or _val("contact_id") or "",
            name=_val("name") or _val("contact_name") or "",
            title=_val("title") or _val("role") or "",
            company=_val("company") or "",
            phone=_val("phone") or "",
            contact_type=_val("contact_type") or "",
        )

    def getName(self):
        """
        Return the contact's name.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. name = contact.getName()
        """
        return self.name

    def getTitle(self):
        """
        Return the contact's title or role.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. title = contact.getTitle()
        """
        return self.title


if __name__ == "__main__":
    ct1 = Contact("10", "Jane Doe", "VP Sales", "FIU Tech", "305-555-0199", "Decision Maker")
    assert ct1.getName() == "Jane Doe"
    assert ct1.getTitle() == "VP Sales"
    Log.i(f"Contact created: {ct1.getName()} - {ct1.getTitle()}")

    ct2 = Contact.from_dict({"ID": 11, "NAME": "Alex Perez", "TITLE": "Engineer", "PHONE": "555-1234"})
    assert ct2.getName() == "Alex Perez"
    assert ct2.getTitle() == "Engineer"
    Log.i(f"Contact from_dict: {ct2.getName()} ({ct2.getTitle()})")

    Log.i("Testing complete - Contact checks passed")
