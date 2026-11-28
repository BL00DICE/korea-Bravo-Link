"""
bravo_leds.py
Module pour piloter les LEDs du Honeycomb Bravo (VID 0x294B, PID 0x1901)
via le feature report vendor (usage page 0xff00).

Installation requise :
    pip install pywinusb
"""

import pywinusb.hid as hid
from bravo_inputs import InputState

VENDOR_ID = 0x294B
PRODUCT_ID = 0x1901

# Table de correspondance etablie par test manuel
LED_MAP = {
    "HDG": 0x1,
    "NAV": 0x2,
    "APR": 0x3,
    "REV": 0x4,
    "ALT": 0x5,
    "VS": 0x6,
    "IAS": 0x7,
    "AUTOPILOT": 0x8,
    "GEAR_LEFT_GREEN": 0x9,
    "GEAR_LEFT_RED": 0xA,
    "GEAR_NOSE_GREEN": 0xB,
    "GEAR_NOSE_RED": 0xC,
    "GEAR_RIGHT_GREEN": 0xD,
    "GEAR_RIGHT_RED": 0xE,
    "MASTER_WARNING": 0xF,
    "ENGINE_FIRE": 0x10,
    "LOW_OIL_PRESSURE": 0x11,
    "LOW_FUEL_PRESSURE": 0x12,
    "ANTI_ICE": 0x13,
    "STARTER_ENGAGED": 0x14,
    "APU": 0x15,
    "MASTER_CAUTION": 0x16,
    "VACUUM": 0x17,
    "LOW_HYD_PRESSURE": 0x18,
    "AUX_FUEL_PUMP": 0x19,
    "PARKING_BRAKE": 0x1A,
    "LOW_VOLTS": 0x1B,
    "DOOR": 0x1C,
}


class BravoLeds:
    def __init__(self):
        self.inputs = InputState()
        self.device = None
        self.report = None
        self._state = {name: 0 for name in LED_MAP}

    def connect(self):
        devices = hid.HidDeviceFilter(vendor_id=VENDOR_ID, product_id=PRODUCT_ID).get_devices()
        if not devices:
            raise RuntimeError("Bravo non trouve.")
        self.input_devices = []
        self.device = None
        for index, dev in enumerate(devices):
            try:
                dev.open()
                self.input_devices.append(dev)
                dev.set_raw_data_handler(lambda data, index=index: self.inputs.feed(data, index))
                reports = dev.find_feature_reports()
                if self.device is None and any(any(isinstance(k,int) and k & 0xffff == 1 for k in r.keys()) for r in reports):
                    self.device = dev
            except Exception:
                continue
        if self.device is None:
            self.close()
            raise RuntimeError("Interface LED introuvable")
        feature_reports = self.device.find_feature_reports()
        if not feature_reports:
            raise RuntimeError("Feature report introuvable.")
        self.report = next(r for r in feature_reports if any(isinstance(k,int) and k & 0xffff == 1 for k in r.keys()))
        # construit la correspondance nom -> vraie cle du report
        self._keys_by_usage = {}
        for key in self.report.keys():
            usage_id = key & 0xFFFF if isinstance(key, int) else key
            self._keys_by_usage[usage_id] = key

    def set(self, name: str, value: bool):
        """Active ou desactive une LED par son nom (voir LED_MAP)."""
        if name not in LED_MAP:
            raise KeyError(f"LED inconnue : {name}")
        self._state[name] = 1 if value else 0

    def set_many(self, **kwargs):
        """set_many(GEAR_LEFT_GREEN=True, GEAR_LEFT_RED=False, ...)"""
        for name, value in kwargs.items():
            self.set(name, value)

    def apply(self):
        """Envoie l'etat courant de toutes les LEDs au Bravo."""
        for name, usage_id in LED_MAP.items():
            key = self._keys_by_usage.get(usage_id)
            if key is not None:
                self.report[key] = self._state[name]
        if self.report.send() is False:
            raise OSError("Echec envoi HID Bravo")

    def all_off(self):
        for name in self._state:
            self._state[name] = 0
        self.apply()

    def close(self):
        try:
            if self.report is not None:
                self.all_off()
        finally:
            for dev in getattr(self, "input_devices", []):
                try: dev.close()
                except Exception: pass
            self.input_devices = []
            self.device = None
            self.report = None


# --- Exemple d'utilisation autonome ---
if __name__ == "__main__":
    import time

    leds = BravoLeds()
    leds.connect()

    print("Test : train sorti (3 verts) pendant 3 secondes...")
    leds.set_many(GEAR_LEFT_GREEN=True, GEAR_NOSE_GREEN=True, GEAR_RIGHT_GREEN=True)
    leds.apply()
    time.sleep(3)

    print("Test : train en transit (3 rouges) pendant 3 secondes...")
    leds.set_many(
        GEAR_LEFT_GREEN=False, GEAR_LEFT_RED=True,
        GEAR_NOSE_GREEN=False, GEAR_NOSE_RED=True,
        GEAR_RIGHT_GREEN=False, GEAR_RIGHT_RED=True,
    )
    leds.apply()
    time.sleep(3)

    leds.close()
    print("LEDs eteintes, deconnecte.")
