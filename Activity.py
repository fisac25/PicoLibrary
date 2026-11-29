"""
# Activity.py
# Represents a CRM Activity record associated with a Customer.
# Author: fisac25
"""

from Log import *


class Activity:
    """
    Domain model representing an **Activity** entity logged for a customer.

    Attributes match the Oracle APEX/ORDS activity schema and class diagram.
    """

    def __init__(self, id="", activity_type="", name="", description="",
                 activity_date="", owner="", location=""):
        """
        Initialize an Activity instance.

        Parameters:
        ----------
        id : str
            Unique activity identifier.
        activity_type : str, optional
            Type of activity (e.g., Call, Meeting) (default: "").
        name : str, optional
            Activity title or name (default: "").
        description : str, optional
            Details or notes about the activity (default: "").
        activity_date : str, optional
            Date/timestamp string of the activity (default: "").
        owner : str, optional
            Person responsible for the activity (default: "").
        location : str, optional
            Location where the activity occurred (default: "").

        Examples:
        ---------
        1. act = Activity("5", "Meeting", "Kickoff", "Demo unit", "2026-11-28", "Daniel", "Room 201")
        2. act = Activity.from_dict({"id": 5, "name": "Kickoff", "activity_type": "Meeting"})
        """
        self.id = str(id)
        self.activity_type = activity_type or ""
        self.name = name or ""
        self.description = description or ""
        self.activity_date = activity_date or ""
        self.owner = owner or ""
        self.location = location or ""

    @classmethod
    def from_dict(cls, data):
        """
        Create an Activity from a JSON dictionary (handles lowercase or uppercase ORDS keys).

        Parameters:
        ----------
        data : dict
            JSON dictionary representing an activity row.

        Examples:
        ---------
        1. activity = Activity.from_dict(item)
        """
        def _val(key):
            return data.get(key) if key in data else data.get(key.upper(), "")

        return cls(
            id=_val("id") or _val("activity_id") or "",
            activity_type=_val("activity_type") or _val("type") or "",
            name=_val("name") or _val("activity_name") or "",
            description=_val("description") or _val("notes") or "",
            activity_date=_val("activity_date") or _val("date") or "",
            owner=_val("owner") or "",
            location=_val("location") or "",
        )

    def getName(self):
        """
        Return the activity name.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. name = activity.getName()
        """
        return self.name

    def getType(self):
        """
        Return the activity type.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. kind = activity.getType()
        """
        return self.activity_type

    def getDate(self):
        """
        Return the activity date string.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. dt = activity.getDate()
        """
        return self.activity_date


if __name__ == "__main__":
    a1 = Activity("5", "Meeting", "Q4 Review", "Discussed rollout", "2026-11-28", "Daniel", "Miami")
    assert a1.getName() == "Q4 Review"
    assert a1.getType() == "Meeting"
    assert a1.getDate() == "2026-11-28"
    Log.i(f"Activity created: {a1.getName()} [{a1.getType()}] on {a1.getDate()}")

    a2 = Activity.from_dict({"ID": 6, "ACTIVITY_TYPE": "Call", "NAME": "Intro", "ACTIVITY_DATE": "2026-11-29"})
    assert a2.getName() == "Intro"
    assert a2.getType() == "Call"
    assert a2.getDate() == "2026-11-29"
    Log.i(f"Activity from_dict: {a2.getName()} [{a2.getType()}] on {a2.getDate()}")

    Log.i("Testing complete - Activity checks passed")
