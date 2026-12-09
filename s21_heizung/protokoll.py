"""Fehlerprotokoll: die letzten Warnungen und Fehler der Integration, lesbar im Panel (ohne HA-Logs)."""

from __future__ import annotations

import logging
import time
from collections import deque
from typing import Any

MAX = 50
_PAKET = __name__.rsplit(".", 1)[0]  # custom_components.s21_heizung


class Protokoll(logging.Handler):
    def __init__(self) -> None:
        super().__init__(level=logging.WARNING)
        self.eintraege: deque[dict[str, Any]] = deque(maxlen=MAX)

    def emit(self, record: logging.LogRecord) -> None:
        try:
            text = record.getMessage()
        except Exception:  # noqa: BLE001
            text = str(record.msg)
        if record.exc_info and record.exc_info[1] is not None:
            err = record.exc_info[1]
            text += f" – {type(err).__name__}: {err}"
        quelle = record.name.rsplit(".", 1)[-1]
        letzter = self.eintraege[-1] if self.eintraege else None
        if letzter and letzter["text"] == text[:600] and letzter["quelle"] == quelle:
            letzter["anzahl"] += 1
            letzter["zeit"] = time.time()
            return
        self.eintraege.append({"zeit": time.time(), "stufe": record.levelname, "quelle": quelle, "text": text[:600], "anzahl": 1})

    def liste(self) -> list[dict[str, Any]]:
        return list(reversed(self.eintraege))

    def leeren(self) -> None:
        self.eintraege.clear()


_HANDLER: Protokoll | None = None


def protokoll() -> Protokoll:
    """Handler einmalig an den Logger der Integration hängen (auch nach Neuladen nur einmal)."""
    global _HANDLER
    if _HANDLER is None:
        log = logging.getLogger(_PAKET)
        _HANDLER = next((h for h in log.handlers if isinstance(h, Protokoll)), None) or Protokoll()
        if _HANDLER not in log.handlers:
            log.addHandler(_HANDLER)
    return _HANDLER
