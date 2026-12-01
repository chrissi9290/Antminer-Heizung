# In HACS aufnehmen lassen (Standard-Liste)

Damit „Antminer Heizung“ in HACS ohne „Benutzerdefiniertes Repository“ gefunden wird:

1. **GitHub-Repository vorbereiten**
   - Beschreibung (oben rechts, „About“): z. B. *Bitcoin-Miner (Antminer S21 Hydro u. a.) als Heizung und für PV-Überschuss – Home Assistant Integration*
   - Topics: `home-assistant`, `hacs`, `homeassistant-integration`, `bitcoin`, `antminer`, `mining`, `heating`, `pv`
   - Issues aktiviert lassen.
2. **Prüfungen grün**: Unter „Actions“ müssen *hassfest* und *HACS* ohne Fehler laufen (Workflow `validate.yml`).
3. **Release anlegen**: Tag `v2.4.0` (gleich der Version in `manifest.json`) mit kurzem Änderungstext.
   Der Workflow `release.yml` hängt die ZIP-Datei automatisch an.
4. **Logo**: liegt seit 2.4 unter `custom_components/s21_heizung/brand/` (ab Home Assistant 2026.3 wird es direkt angezeigt –
   ein Eintrag im brands-Repository ist dafür nicht mehr nötig).
5. **Antrag stellen**: Im Repository [hacs/default](https://github.com/hacs/default) einen Pull Request öffnen und in der Datei
   `integration` die Zeile `chrissi9290/Antminer-Heizung` alphabetisch einfügen. Die Vorlage des Pull Requests ausfüllen
   (Links zum Release und zu den grünen Prüfungen).
6. Die HACS-Prüfung läuft automatisch; danach wird der Antrag von Hand freigegeben. Das kann einige Wochen dauern.
