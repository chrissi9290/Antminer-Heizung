# Tests

Kleine Skripte ohne Home Assistant und ohne pytest – Home Assistant wird durch Stubs ersetzt.

```bash
python3 tests/run_all.py          # alle
python3 tests/run_all.py v41      # nur bestimmte
```

Sie prüfen u. a. Regelung, Pumpen, Energiemanager, kleine Miner (Profile, Auto-Tune, Pool-Wächter),
Strategie (Optimierung, COP, 48-h-Plan, günstige Stunden, Überladen, Kälte-Vorsorge, Rückblick,
Bericht, Simulation), Selbsttest, „Nur beobachten“ und das Zurücksetzen.
Sie laufen bei jedem Push automatisch (GitHub Actions, `.github/workflows/tests.yml`).
