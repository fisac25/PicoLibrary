"""
# main.py
# Entry point for the Lab 4 IoT CRM application on Raspberry Pi Pico 2W.
# Author: fisac25
"""

import sys

for _p in [".", "..", "../Do_Not_Submit", "Lab4/Do_Not_Submit", "Lab4/To_Submit"]:
    if _p not in sys.path:
        sys.path.append(_p)

from Log import *
from WiFiManager import WiFiManager
from CRMService import CRMService
from CRMModel import CRMModel
from CRMView import CRMView
from CRMController import CRMController

# ==============================================================================
# WiFi & API Configuration (Update WIFI_SSID / WIFI_PASSWORD for your hotspot)
# ==============================================================================
WIFI_SSID = "DFR"
WIFI_PASSWORD = "ESP_lamejor"
BASE_URL = "https://iacademy.oracle.com/ords/ism6205/customer"

# ==============================================================================
# Hardware Pin Configuration (Matches Lab 2 / Lab 3 wiring)
# ==============================================================================
LCD_SDA_PIN = 0         # I2C0 SDA (GP0)
LCD_SCL_PIN = 1         # I2C0 SCL (GP1)
LIGHTSTRIP_PIN = 2      # NeoPixel LightStrip (GP2)
NUM_LEDS = 8            # 8-LED NeoPixel strip
GREEN_BTN_PIN = 10      # Green Button - Select / Confirm (GP10)
BLUE_BTN_PIN = 11       # Blue Button - Next / Cycle (GP11)
RED_BTN_PIN = 12        # Red Button - Back / Return (GP12)
BUZZER_PIN = 15         # Passive Buzzer PWM (GP15)


def init_hardware():
    """Initialize PicoLibrary hardware drivers (with desktop simulation fallbacks)."""
    try:
        from Displays import LCDDisplay
        from LightStrip import LightStrip
        from Buzzer import PassiveBuzzer
        from Button import Button

        lcd = LCDDisplay(sda=LCD_SDA_PIN, scl=LCD_SCL_PIN)
        lightstrip = LightStrip(pin=LIGHTSTRIP_PIN, name="CRMStrip", numleds=NUM_LEDS)
        buzzer = PassiveBuzzer(pin=BUZZER_PIN, name="CRMBuzzer")
        green_btn = Button(pin=GREEN_BTN_PIN, name="green", lowActive=True)
        blue_btn = Button(pin=BLUE_BTN_PIN, name="blue", lowActive=True)
        red_btn = Button(pin=RED_BTN_PIN, name="red", lowActive=True)
        return lcd, lightstrip, buzzer, green_btn, blue_btn, red_btn
    except Exception as e:
        Log.w(f"Hardware unavailable ({e}); using simulation mocks.")

        class SimLCD:
            def clear(self): pass
            def showText(self, text, row=0, col=0): Log.i(f"[LCD Row {row}]: {text}")

        class SimStrip:
            def setColor(self, color, numPixels=None): Log.i(f"[LightStrip]: {color} pixels={numPixels}")

        class SimBuzzer:
            def beep(self, tone=500, duration=150): Log.i(f"[Buzzer]: {tone}Hz {duration}ms")

        class SimBtn:
            def __init__(self, name): self._name = name
            def setHandler(self, h): pass

        return SimLCD(), SimStrip(), SimBuzzer(), SimBtn("green"), SimBtn("blue"), SimBtn("red")


def main():
    """Assemble MVC components and run the IoT CRM controller."""
    lcd, lightstrip, buzzer, green_btn, blue_btn, red_btn = init_hardware()

    wifi = WiFiManager(WIFI_SSID, WIFI_PASSWORD)
    service = CRMService(baseURL=BASE_URL, wifi=wifi)
    model = CRMModel(service)
    view = CRMView(lcd, lightstrip, buzzer)
    controller = CRMController(model, view, wifi, green_btn, blue_btn, red_btn)

    try:
        controller.run()
    except KeyboardInterrupt:
        Log.i("CRM application stopped by user.")
    finally:
        controller.stop()


if __name__ == "__main__":
    main()
