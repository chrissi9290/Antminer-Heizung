"""Schlanker Modbus-Client (TCP und RTU über TCP) – ohne fremde Bibliotheken, ohne Home Assistant.

Funktionen: 3 (Holding lesen), 4 (Input lesen), 6 (ein Register schreiben), 16 (mehrere schreiben).
Datentypen: u16, i16, u32, i32, u64, f32 (Wortfolge „big“ wie bei fast allen Wechselrichtern, auf Wunsch „little“).
Dazu ein SunSpec-Suchlauf (Modelle ab 40000) für Fronius, SMA und andere SunSpec-Geräte.
"""

from __future__ import annotations

import asyncio
import math
import struct
from typing import Any

TYPEN = {"u16": 1, "i16": 1, "u32": 2, "i32": 2, "u64": 4, "i64": 4, "f32": 2, "f64": 4}
NAN = {"u16": 0xFFFF, "i16": 0x8000, "u32": 0xFFFFFFFF, "i32": 0x80000000}


class ModbusFehler(Exception):
    pass


def _crc(data: bytes) -> bytes:
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return struct.pack("<H", crc)


def decode(regs: list[int], typ: str, wortfolge: str = "big") -> float | None:
    """Register → Zahl. Gibt None für die üblichen „kein Wert“-Muster (0xFFFF, 0x8000 …) zurück."""
    n = TYPEN[typ]
    w = list(regs[:n])
    if wortfolge == "little":
        w.reverse()
    raw = b"".join(struct.pack(">H", x & 0xFFFF) for x in w)
    if typ == "u16":
        v = struct.unpack(">H", raw)[0]
    elif typ == "i16":
        v = struct.unpack(">h", raw)[0]
        if (v & 0xFFFF) == NAN["i16"]:
            return None
    elif typ == "u32":
        v = struct.unpack(">I", raw)[0]
    elif typ == "i32":
        v = struct.unpack(">i", raw)[0]
        if (v & 0xFFFFFFFF) == NAN["i32"]:
            return None
    elif typ == "u64":
        v = struct.unpack(">Q", raw)[0]
    elif typ == "i64":
        v = struct.unpack(">q", raw)[0]
    else:
        v = struct.unpack(">d" if typ == "f64" else ">f", raw)[0]
        return None if math.isnan(v) else v
    if typ in ("u16", "u32") and v == NAN[typ]:
        return None
    return v


def encode(wert: float, typ: str, wortfolge: str = "big") -> list[int]:
    """Zahl → Register."""
    if typ in ("f32", "f64"):
        raw = struct.pack(">d" if typ == "f64" else ">f", float(wert))
    else:
        v = int(round(wert))
        fmt = {"u16": ">H", "i16": ">h", "u32": ">I", "i32": ">i", "u64": ">Q", "i64": ">q"}[typ]
        if typ.startswith("u"):
            v = max(0, v)
        raw = struct.pack(fmt, v)
    regs = [struct.unpack(">H", raw[i:i + 2])[0] for i in range(0, len(raw), 2)]
    if wortfolge == "little":
        regs.reverse()
    return regs


class ModbusClient:
    """Eine Verbindung je Gerät; Anfragen laufen nacheinander (viele Wechselrichter vertragen nur einen Client)."""

    def __init__(self, host: str, port: int = 502, rtu: bool = False, timeout: float = 4.0) -> None:
        self.host, self.port, self.rtu, self.timeout = host, int(port or 502), rtu, timeout
        self._r: asyncio.StreamReader | None = None
        self._w: asyncio.StreamWriter | None = None
        self._tid = 0
        self._lock = asyncio.Lock()

    async def _verbinden(self) -> None:
        if self._w is not None and not self._w.is_closing():
            return
        self._r, self._w = await asyncio.wait_for(asyncio.open_connection(self.host, self.port), self.timeout)

    async def schliessen(self) -> None:
        if self._w is not None:
            try:
                self._w.close()
                await self._w.wait_closed()
            except Exception:  # noqa: BLE001
                pass
        self._r = self._w = None

    async def _anfrage(self, unit: int, pdu: bytes) -> bytes:
        async with self._lock:
            for versuch in (1, 2):
                try:
                    await self._verbinden()
                    assert self._r is not None and self._w is not None
                    if self.rtu:
                        adu = bytes([unit]) + pdu
                        self._w.write(adu + _crc(adu))
                        await self._w.drain()
                        antwort = await asyncio.wait_for(self._rtu_lesen(), self.timeout)
                        if antwort[0] != unit or _crc(antwort[:-2]) != antwort[-2:]:
                            raise ModbusFehler("RTU-Antwort fehlerhaft (Prüfsumme)")
                        return self._pruefen(pdu, antwort[1:-2])
                    self._tid = (self._tid + 1) & 0xFFFF
                    mbap = struct.pack(">HHHB", self._tid, 0, len(pdu) + 1, unit)
                    self._w.write(mbap + pdu)
                    await self._w.drain()
                    kopf = await asyncio.wait_for(self._r.readexactly(7), self.timeout)
                    tid, _pid, laenge, _u = struct.unpack(">HHHB", kopf)
                    rest = await asyncio.wait_for(self._r.readexactly(laenge - 1), self.timeout)
                    if tid != self._tid:
                        raise ModbusFehler("Antwort gehört zu einer anderen Anfrage")
                    return self._pruefen(pdu, rest)
                except ModbusFehler:
                    raise
                except (OSError, asyncio.TimeoutError, asyncio.IncompleteReadError) as err:
                    await self.schliessen()
                    if versuch == 2:
                        raise ModbusFehler(f"{self.host}:{self.port} antwortet nicht ({type(err).__name__})") from err
        raise ModbusFehler("unerreichbar")

    async def _rtu_lesen(self) -> bytes:
        assert self._r is not None
        kopf = await self._r.readexactly(2)
        fc = kopf[1]
        if fc & 0x80:
            return kopf + await self._r.readexactly(3)
        if fc in (3, 4):
            n = await self._r.readexactly(1)
            return kopf + n + await self._r.readexactly(n[0] + 2)
        return kopf + await self._r.readexactly(6)

    @staticmethod
    def _pruefen(pdu: bytes, antwort: bytes) -> bytes:
        if antwort[0] & 0x80:
            code = antwort[1] if len(antwort) > 1 else 0
            text = {1: "Funktion nicht erlaubt", 2: "Register gibt es nicht", 3: "Wert nicht erlaubt", 4: "Gerätefehler", 6: "Gerät beschäftigt"}.get(code, f"Fehler {code}")
            raise ModbusFehler(f"Gerät meldet: {text}")
        if antwort[0] != pdu[0]:
            raise ModbusFehler("falsche Antwort")
        return antwort

    async def lesen(self, unit: int, adresse: int, anzahl: int, art: str = "holding") -> list[int]:
        fc = 4 if art == "input" else 3
        a = await self._anfrage(unit, struct.pack(">BHH", fc, adresse, anzahl))
        n = a[1] // 2
        return list(struct.unpack(f">{n}H", a[2:2 + n * 2]))

    async def wert(self, unit: int, adresse: int, typ: str = "u16", art: str = "holding", wortfolge: str = "big") -> float | None:
        return decode(await self.lesen(unit, adresse, TYPEN[typ], art), typ, wortfolge)

    async def schreiben(self, unit: int, adresse: int, wert: float, typ: str = "u16", wortfolge: str = "big", mehrfach: bool | None = None) -> None:
        regs = encode(wert, typ, wortfolge)
        if len(regs) == 1 and not mehrfach:
            await self._anfrage(unit, struct.pack(">BHH", 6, adresse, regs[0]))
        else:
            await self._anfrage(unit, struct.pack(">BHHB", 16, adresse, len(regs), len(regs) * 2) + b"".join(struct.pack(">H", r) for r in regs))

    # ---------------------------------------------------------------- SunSpec
    async def sunspec_modelle(self, unit: int, start: int = 40000) -> dict[int, int]:
        """Suchlauf: {Modellnummer: Startadresse des Modells (dort steht die ID)}."""
        kopf = await self.lesen(unit, start, 2)
        if kopf != [0x5375, 0x6E53]:  # „SunS“
            raise ModbusFehler("kein SunSpec-Gerät (Kennung „SunS“ fehlt)")
        adr = start + 2
        out: dict[int, int] = {}
        for _ in range(60):
            mid, laenge = await self.lesen(unit, adr, 2)
            if mid == 0xFFFF:
                break
            out.setdefault(mid, adr)
            adr += 2 + laenge
        return out
