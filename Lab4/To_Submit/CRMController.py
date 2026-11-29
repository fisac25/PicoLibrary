"""
# CRMController.py
# MVC Controller coordinating buttons, WiFiManager, CRMModel, and CRMView.
# Author: fisac25
"""

import time
from Log import *


class CRMController:
    """
    Controller layer in the MVC architecture following Sequence B.1 & B.2
    (lazy loading of customer contacts and activities upon customer selection).
    """

    def __init__(self, model, view, wifi, greenButton, blueButton, redButton):
        """
        Initialize CRMController and register button handlers.

        Parameters:
        ----------
        model : CRMModel
            Data model managing customers, contacts, and activities.
        view : CRMView
            Hardware view rendering output to LCD, LightStrip, and Buzzer.
        wifi : WiFiManager
            WiFi connection manager.
        greenButton : Button
            Select / Confirm button.
        blueButton : Button
            Next / Cycle button.
        redButton : Button
            Back / Return button.

        Examples:
        ---------
        1. ctrl = CRMController(model, view, wifi, green_btn, blue_btn, red_btn)
        2. ctrl.run()
        """
        self.model = model
        self.view = view
        self.wifi = wifi
        self.currentIndex = 0
        self.currentScreen = "CUSTOMERS"
        self.greenButton = greenButton
        self.blueButton = blueButton
        self.redButton = redButton

        self._menuOption = 0
        self._running = False
        self._pendingButton = None

        # Register this controller as the PicoLibrary Button handler
        for btn in (self.greenButton, self.blueButton, self.redButton):
            if btn is not None and hasattr(btn, "setHandler"):
                btn.setHandler(self)

    def buttonPressed(self, name):
        """
        Handle PicoLibrary Button IRQ press events safely by deferring to main loop.

        Parameters:
        ----------
        name : str
            Name of the pressed button ('green', 'blue', or 'red').

        Examples:
        ---------
        1. controller.buttonPressed("blue")
        """
        self._pendingButton = name

    def buttonReleased(self, name):
        """
        Handle PicoLibrary Button release events.

        Parameters:
        ----------
        name : str
            Name of the released button.

        Examples:
        ---------
        1. controller.buttonReleased("blue")
        """
        pass

    def _current_customer(self):
        """Return currently highlighted/selected Customer or None."""
        if self.currentScreen == "CUSTOMERS":
            customers = self.model.getCustomers()
            if customers and 0 <= self.currentIndex < len(customers):
                return customers[self.currentIndex]
        return self.model.selectedCustomer

    def start(self):
        """
        Execute startup sequence (Sequence B.1): welcome, WiFi connect, and loadCustomers.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. ctrl.start()
        """
        Log.i("CRMController: start()")
        self.view.showWelcome()

        if not self.wifi.connect():
            self.view.showError("WiFi Failed")
            return False

        self.view.showLoading()
        customers = self.model.loadCustomers()
        if not customers:
            self.view.showError("No Customers")
            return False

        self.currentIndex = 0
        self.currentScreen = "CUSTOMERS"
        self.view.showCustomer(customers[0])
        return True

    def run(self):
        """
        Start the CRM application and process button events until stopped.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. ctrl.run()
        """
        Log.i("CRMController: run()")
        if not self.start():
            return

        self._running = True
        while self._running:
            btn = self._pendingButton
            if btn is not None:
                self._pendingButton = None
                if btn == "green":
                    self.select()
                elif btn == "blue":
                    self.next()
                elif btn == "red":
                    self.back()
            time.sleep(0.05)

    def stop(self):
        """
        Stop the controller event loop cleanly.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. ctrl.stop()
        """
        self._running = False
        for btn in (self.greenButton, self.blueButton, self.redButton):
            if btn is not None and hasattr(btn, "setHandler"):
                btn.setHandler(None)

    def next(self):
        """
        Advance to the next item or menu option on the active screen.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. ctrl.next()
        """
        Log.i(f"CRMController: next() on {self.currentScreen}")
        if self.currentScreen == "CUSTOMERS":
            customers = self.model.getCustomers()
            if customers:
                self.currentIndex = (self.currentIndex + 1) % len(customers)
                self.view.showCustomer(customers[self.currentIndex])
        elif self.currentScreen == "MENU":
            self._menuOption = (self._menuOption + 1) % 2
            self.view.showMenu(self._menuOption)
        elif self.currentScreen == "CONTACTS" and self.model.selectedCustomer:
            contacts = self.model.getContacts(self.model.selectedCustomer.getId())
            if contacts:
                self.currentIndex = (self.currentIndex + 1) % len(contacts)
                self.view.showContact(contacts[self.currentIndex])
        elif self.currentScreen == "ACTIVITIES" and self.model.selectedCustomer:
            activities = self.model.getActivities(self.model.selectedCustomer.getId())
            if activities:
                self.currentIndex = (self.currentIndex + 1) % len(activities)
                self.view.showActivity(activities[self.currentIndex])

    def select(self):
        """
        Confirm selection on the current screen.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. ctrl.select()
        """
        Log.i(f"CRMController: select() on {self.currentScreen}")
        if self.currentScreen == "CUSTOMERS":
            self.selectCustomer()
        elif self.currentScreen == "MENU":
            if self._menuOption == 0:
                self.browseContacts()
            else:
                self.browseActivities()
        elif self.currentScreen == "CONTACTS":
            self.browseActivities()
        elif self.currentScreen == "ACTIVITIES":
            self.browseContacts()

    def back(self):
        """
        Navigate back to the previous menu or customer list.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. ctrl.back()
        """
        Log.i(f"CRMController: back() from {self.currentScreen}")
        if self.currentScreen in ("CONTACTS", "ACTIVITIES"):
            self.currentScreen = "MENU"
            self.view.showMenu(self._menuOption)
        elif self.currentScreen == "MENU":
            self.currentScreen = "CUSTOMERS"
            customers = self.model.getCustomers()
            if customers:
                if self.model.selectedCustomer in customers:
                    self.currentIndex = customers.index(self.model.selectedCustomer)
                self.view.showCustomer(customers[self.currentIndex])

    def selectCustomer(self):
        """
        Select the active customer, lazy-load contacts & activities, and open menu.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. ctrl.selectCustomer()
        """
        customer = self._current_customer()
        if not customer:
            return
        cid = customer.getId()
        Log.i(f"CRMController: selectCustomer({cid})")

        self.model.selectCustomer(cid)
        self.view.showLoading()
        self.model.loadCustomerDetails(cid)

        contacts = self.model.getContacts(cid)
        activities = self.model.getActivities(cid)
        self.view.playBeep()
        self.view.updateLights(len(contacts), len(activities))

        self.currentScreen = "MENU"
        self._menuOption = 0
        self.view.showMenu(self._menuOption)

    def browseContacts(self):
        """
        Enter Contacts browsing mode for the selected customer.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. ctrl.browseContacts()
        """
        if not self.model.selectedCustomer:
            return
        cid = self.model.selectedCustomer.getId()
        Log.i(f"CRMController: browseContacts({cid})")
        contacts = self.model.getContacts(cid)
        self.currentScreen = "CONTACTS"
        self.currentIndex = 0
        if contacts:
            self.view.showContact(contacts[0])
        else:
            self.view.showError("No Contacts")

    def browseActivities(self):
        """
        Enter Activities browsing mode for the selected customer and update LightStrip.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. ctrl.browseActivities()
        """
        if not self.model.selectedCustomer:
            return
        cid = self.model.selectedCustomer.getId()
        Log.i(f"CRMController: browseActivities({cid})")
        contacts = self.model.getContacts(cid)
        activities = self.model.getActivities(cid)
        self.currentScreen = "ACTIVITIES"
        self.currentIndex = 0
        if activities:
            self.view.showActivity(activities[0])
        else:
            self.view.showError("No Activities")
        self.view.updateLights(len(contacts), len(activities))


if __name__ == "__main__":
    from Customer import Customer
    from Contact import Contact
    from Activity import Activity
    from CRMModel import CRMModel
    from CRMView import CRMView

    class MockService:
        def getCustomers(self):
            return [Customer("1", "Daniel Corp", "VIP", "", "Miami")]

        def getContacts(self, cid):
            return [Contact("10", "Daniel", "Architect")]

        def getActivities(self, cid):
            return [Activity("20", "Meeting", "Lab4 Demo", "", "2026-11-28")]

    class MockWiFi:
        def connect(self):
            return True

    class MockLCD:
        def clear(self): pass
        def showText(self, text, row=0, col=0): Log.i(f"  [LCD {row}]: {text}")

    class MockStrip:
        def setColor(self, color, numPixels=None): Log.i(f"  [Strip]: {color} ({numPixels})")

    class MockBuzzer:
        def beep(self, tone=500, duration=150): Log.i(f"  [Buzzer]: {tone}Hz")

    class MockBtn:
        def setHandler(self, h): pass

    model = CRMModel(MockService())
    view = CRMView(MockLCD(), MockStrip(), MockBuzzer())
    ctrl = CRMController(model, view, MockWiFi(), MockBtn(), MockBtn(), MockBtn())

    assert ctrl.start() is True
    ctrl.selectCustomer()
    ctrl.browseContacts()
    ctrl.back()
    ctrl.browseActivities()
    ctrl.stop()

    Log.i("Testing complete - CRMController checks passed")
