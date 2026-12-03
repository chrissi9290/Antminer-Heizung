#!/usr/bin/env python3
"""Alle Tests der Energiezentrale ausführen – ohne Home Assistant (eigene Stubs).

    python3 tests/run_all.py            # alle
    python3 tests/run_all.py v41 v42    # nur Tests, deren Name das enthält

Die Tests sind kleine Skripte (kein pytest nötig). Jedes läuft in einem eigenen Prozess
in einem Arbeitsordner, in dem @@REPO@@ durch den Pfad dieses Repos ersetzt ist.
"""

from __future__ import annotations

import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

HIER = pathlib.Path(__file__).resolve().parent
REPO = HIER.parent


def main() -> int:
    filter_ = sys.argv[1:]
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="ez-tests-"))
    out = tmp / "out"
    out.mkdir()
    for f in HIER.glob("*.py"):
        if f.name == "run_all.py":
            continue
        text = f.read_text(encoding="utf-8").replace("@@REPO@@", str(REPO)).replace("@@TMP@@", str(out))
        (tmp / f.name).write_text(text, encoding="utf-8")
    tests = sorted(p for p in tmp.glob("test_*.py") if not filter_ or any(x in p.name for x in filter_))
    fehler = []
    t0 = time.time()
    for t in tests:
        r = subprocess.run([sys.executable, t.name], cwd=tmp, capture_output=True, text=True, timeout=300)
        ok = r.returncode == 0
        print(f"{'✓' if ok else '✗'} {t.name}")
        if not ok:
            fehler.append(t.name)
            print("   " + "\n   ".join((r.stdout + r.stderr).strip().splitlines()[-8:]))
    print(f"\n{len(tests) - len(fehler)} von {len(tests)} Tests ok ({time.time() - t0:.0f} s)")
    shutil.rmtree(tmp, ignore_errors=True)
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
