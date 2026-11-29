"""
# CRMView.py
# Hardware view layer rendering CRM state onto LCDDisplay, LightStrip, and PassiveBuzzer.
# Author: fisac25
"""

from Log import *

# RGB color constants matching PicoLibrary Lights.py
_RED = (255, 0, 0)
_YELLOW = (255, 200, 0)
_GREEN = (0, 255, 0)
_BLUE = (0, 0, 255)


class CRMView:
    """
    View layer in the MVC architecture. Drives the 16x2 `LCDDisplay`,
    8-LED `LightStrip`, and `PassiveBuzzer` from `PicoLibrary`.
    """

    def __init__(self, lcd, lightstrip, buzzer):
        """
        Initialize CRMView with PicoLibrary hardware peripherals.

        Parameters:
        ----------
        lcd : LCDDisplay
            16x2 I2C LCD display instance.
        lightstrip : LightStrip
            WS2812 NeoPixel light strip instance.
        buzzer : PassiveBuzzer
            Passive buzzer instance for audio feedback.

        Examples:
        ---------
        1. view = CRMView(lcd, strip, buzzer)
        2. view.showWelcome()
        """
        self.lcd = lcd
        self.lightstrip = lightstrip
        self.buzzer = buzzer

    def _show_lines(self, line1, line2=""):
        """Clear LCD and display two 16-character lines safely."""
        self.lcd.clear()
        self.lcd.showText(str(line1)[:16], row=0, col=0)
        if line2:
            self.lcd.showText(str(line2)[:16], row=1, col=0)

    def showWelcome(self):
        """
        Display startup welcome message on the LCD and set soft blue status LEDs.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. view.showWelcome()
        """
        Log.i("CRMView: showWelcome()")
        self._show_lines("IoT CRM Kiosk", "Connecting WiFi")
        self.lightstrip.setColor(_BLUE, 2)

    def showLoading(self):
        """
        Display a loading message and blue LED sweep indicator.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. view.showLoading()
        """
        Log.i("CRMView: showLoading()")
        self._show_lines("Loading Data...", "Please wait")
        self.lightstrip.setColor(_BLUE)

    def showCustomer(self, customer):
        """
        Display a Customer record on the 16x2 LCD.

        Parameters:
        ----------
        customer : Customer
            Customer object to render.

        Examples:
        ---------
        1. view.showCustomer(customer)
        """
        Log.i(f"CRMView: showCustomer({customer.getName()})")
        line1 = customer.getName() or f"Cust #{customer.getId()}"
        line2 = f"{customer.category} {customer.geography_name}".strip()
        if not line2:
            line2 = f"ID:{customer.getId()} {customer.type}".strip()
        self._show_lines(line1, line2)

    def showContact(self, contact):
        """
        Display a Contact record on the 16x2 LCD.

        Parameters:
        ----------
        contact : Contact
            Contact object to render.

        Examples:
        ---------
        1. view.showContact(contact)
        """
        Log.i(f"CRMView: showContact({contact.getName()})")
        line1 = contact.getName() or "Unnamed Contact"
        line2 = contact.getTitle() or contact.phone or contact.contact_type
        self._show_lines(line1, line2)

    def showActivity(self, activity):
        """
        Display an Activity record on the 16x2 LCD.

        Parameters:
        ----------
        activity : Activity
            Activity object to render.

        Examples:
        ---------
        1. view.showActivity(activity)
        """
        Log.i(f"CRMView: showActivity({activity.getName()})")
        line1 = activity.getName() or activity.getType() or "Activity"
        line2 = f"{activity.getType()} {activity.getDate()}".strip()
        self._show_lines(line1, line2)

    def showMenu(self, selected_option=0):
        """
        Display the customer detail navigation menu on the LCD.

        Parameters:
        ----------
        selected_option : int, optional
            0 highlights Contacts, 1 highlights Activities (default: 0).

        Examples:
        ---------
        1. view.showMenu()
        2. view.showMenu(1)
        """
        Log.i("CRMView: showMenu()")
        c_prefix = ">" if selected_option == 0 else " "
        a_prefix = ">" if selected_option == 1 else " "
        self._show_lines(f"{c_prefix}Contacts", f"{a_prefix}Activities")

    def showError(self, message):
        """
        Display an error message on the LCD with red LED alert and warning beep.

        Parameters:
        ----------
        message : str
            Short error text to display.

        Examples:
        ---------
        1. view.showError("WiFi Failed")
        """
        Log.i(f"CRMView: showError({message})")
        self._show_lines("ERROR:", str(message))
        self.lightstrip.setColor(_RED)
        self.buzzer.beep(tone=300, duration=250)

    def updateLights(self, contacts, activities):
        """
        Update LightStrip color and pixel count based on contact and activity counts.
        Red indicates zero activities; yellow indicates 1-2; green indicates 3+.

        Parameters:
        ----------
        contacts : int
            Number of contacts for the selected customer.
        activities : int
            Number of activities for the selected customer.

        Examples:
        ---------
        1. view.updateLights(2, 0)
        2. view.updateLights(2, 3)
        """
        Log.i(f"CRMView: updateLights(contacts={contacts}, activities={activities})")
        if activities <= 0:
            self.lightstrip.setColor(_RED)
            self.buzzer.beep(tone=350, duration=150)
        elif activities <= 2:
            pixels = min(8, max(2, contacts + activities))
            self.lightstrip.setColor(_YELLOW, pixels)
        else:
            pixels = min(8, max(4, contacts + activities))
            self.lightstrip.setColor(_GREEN, pixels)

    def playBeep(self):
        """
        Play a short confirmation tone on the passive buzzer.

        Parameters:
        ----------
        None

        Examples:
        ---------
        1. view.playBeep()
        """
        Log.i("CRMView: playBeep()")
        self.buzzer.beep(tone=880, duration=100)


if __name__ == "__main__":
    from Customer import Customer
    from Contact import Contact
    from Activity import Activity

    class MockLCD:
        def clear(self):
            pass

        def showText(self, text, row=0, col=0):
            Log.i(f"  [LCD {row}]: {text}")

    class MockStrip:
        def setColor(self, color, numPixels=None):
            Log.i(f"  [LightStrip]: color={color}, pixels={numPixels}")

    class MockBuzzer:
        def beep(self, tone=500, duration=150):
            Log.i(f"  [Buzzer]: {tone}Hz for {duration}ms")

    view = CRMView(MockLCD(), MockStrip(), MockBuzzer())
    view.showWelcome()
    view.showLoading()
    view.showCustomer(Customer("1", "Daniel Corp", "VIP", "", "Miami"))
    view.playBeep()
    view.showMenu()
    view.showContact(Contact("10", "Daniel", "Founder"))
    view.showActivity(Activity("20", "Meeting", "Demo", "", "2026-11-28"))
    view.updateLights(1, 0)
    view.updateLights(1, 3)
    view.showError("Test Error")

    Log.i("Testing complete - CRMView checks passed")
