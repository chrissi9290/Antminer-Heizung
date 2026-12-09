"""7.0.1: negative PV-Sensoren = 0, Kapazität je Gerät statt je Platz."""
REPO = "@@REPO@@"
C = open(REPO + "/custom_components/s21_heizung/controller.py", encoding="utf-8").read()
assert "if v is not None and v < 0 and role in self.PV_ROLLEN" in C and "def _kap(self, soc_rolle" in C and "k = self._kap(rolle, kwh_key)" in C
S = open(REPO + "/custom_components/s21_heizung/frontend/s21-heizung-speicher.js", encoding="utf-8").read()
assert "(g && Number(g.kap_kwh)) || Number(s[kwhK])" in S and "f.pv_negativ" in S
# Bilanz aus dem Screenshot: PV-Sensor −4,84 kW, Netz 8,02 kW Bezug, Akkus laden 7,03 kW
erz_alt, erz_neu, ueb, akku = -4840, 0, -8020, 7030
assert max(0, erz_alt - ueb - akku) == 0 and erz_neu - ueb - akku == 990   # Haus jetzt ~1 kW statt 0 W
print("v701 ok")
