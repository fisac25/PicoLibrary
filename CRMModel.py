"""
# CRMModel.py
# Application data model holding customers, contacts, activities, and selection state.
# Author: fisac25
"""

from Log import *


class CRMModel:
    """
    Model layer in the MVC architecture. Coordinates `CRMService` fetches and
    caches retrieved `Customer`, `Contact`, and `Activity` records in memory.
    """

    def __init__(self, service):
        """
        Initialize CRMModel with a CRMService instance.

        Parameters:
        ----------
        service : CRMService
            Service instance used to fetch CRM records from the REST API.

        Examples:
        ---------
        1. model = CRMModel(CRMService())
        2. model.loadCustomers()
        """
        self.customers = []
        self.contacts = {}
        self.activities = {}
        self.selectedCustomer = None
        self.service = service

    def loadCustomers(self):
        """
        Retrieve all customers via CRMService and store them in the model.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. model.loadCustomers()
        """
        Log.i("CRMModel: loadCustomers()")
        self.customers = self.service.getCustomers()
        return self.customers

    def preloadDetails(self):
        """
        Preload contacts and activities for every customer (Option A support).

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. model.preloadDetails()
        """
        Log.i("CRMModel: preloadDetails()")
        for customer in self.customers:
            self.loadCustomerDetails(customer.getId())

    def loadCustomerDetails(self, id):
        """
        Load contacts and activities for the given customer ID if not already loaded.

        Parameters:
        ----------
        id : str
            Customer ID to load details for.

        Examples:
        ---------
        1. model.loadCustomerDetails("101")
        """
        cid = str(id)
        Log.i(f"CRMModel: loadCustomerDetails({cid})")
        self.contacts[cid] = self.service.getContacts(cid)
        self.activities[cid] = self.service.getActivities(cid)

    def getCustomers(self):
        """
        Return the list of loaded Customer objects.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. customers = model.getCustomers()
        """
        return self.customers

    def getContacts(self, id):
        """
        Return the cached list of Contact objects for a customer ID.

        Parameters:
        ----------
        id : str
            Customer ID.

        Examples:
        ---------
        1. contacts = model.getContacts("101")
        """
        return self.contacts.get(str(id), [])

    def getActivities(self, id):
        """
        Return the cached list of Activity objects for a customer ID.

        Parameters:
        ----------
        id : str
            Customer ID.

        Examples:
        ---------
        1. activities = model.getActivities("101")
        """
        return self.activities.get(str(id), [])

    def selectCustomer(self, id):
        """
        Select and store the Customer matching the provided ID.

        Parameters:
        ----------
        id : str
            Customer ID to select.

        Examples:
        ---------
        1. cust = model.selectCustomer("101")
        """
        cid = str(id)
        Log.i(f"CRMModel: selectCustomer({cid})")
        for customer in self.customers:
            if customer.getId() == cid:
                self.selectedCustomer = customer
                return customer
        self.selectedCustomer = None
        return None


if __name__ == "__main__":
    from Customer import Customer
    from Contact import Contact
    from Activity import Activity

    class MockService:
        def getCustomers(self):
            return [Customer("1", "Acme"), Customer("2", "Beta")]

        def getContacts(self, cid):
            return [Contact("10", f"Contact for {cid}", "Manager")]

        def getActivities(self, cid):
            return [Activity("20", "Call", f"Followup {cid}", "", "2026-11-28")] if cid == "1" else []

    model = CRMModel(MockService())
    model.loadCustomers()
    assert len(model.getCustomers()) == 2

    cust = model.selectCustomer("1")
    assert cust is not None and cust.getName() == "Acme"
    model.loadCustomerDetails("1")
    assert len(model.getContacts("1")) == 1
    assert len(model.getActivities("1")) == 1
    assert len(model.getActivities("2")) == 0

    Log.i("Testing complete - CRMModel checks passed")
