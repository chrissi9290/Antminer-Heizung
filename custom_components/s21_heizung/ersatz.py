"""Vergleichs-Wärme: was die gleiche kWh Wärme mit der vorhandenen Zusatzheizung kostet."""

from __future__ import annotations

from typing import Any

NAMEN = {"oel": "Öl", "gas": "Gas", "wp": "Wärmepumpe", "pellets": "Pellets", "fernwaerme": "Fernwärme", "keiner": "Öl"}


def _f(cfg: dict[str, Any], key: str, vorgabe: float) -> float:
    try:
        v = float(cfg.get(key))
    except (TypeError, ValueError):
        return vorgabe
    return v if v > 0 else vorgabe


def waerme_preis(cfg: dict[str, Any]) -> tuple[float, str]:
    """(€ je kWh Wärme, Name) der Zusatzheizung. Ohne Zusatzheizung: Holz, wenn Kamin, sonst Öl als Maßstab."""
    k = str(cfg.get("kessel") or "")
    if k == "gas":
        return float(cfg.get("gaspreis") or 0) / (_f(cfg, "gas_wirkungsgrad", 95) / 100), "Gas"
    if k == "wp":
        return float(cfg.get("wp_strompreis") or 0) / _f(cfg, "wp_jaz", 3.5), "Wärmepumpe"
    if k == "pellets":
        return float(cfg.get("pelletpreis") or 0) / (_f(cfg, "pellet_kwh_kg", 4.8) * _f(cfg, "pellet_wirkungsgrad", 90) / 100), "Pellets"
    if k == "fernwaerme":
        return float(cfg.get("fw_preis") or 0), "Fernwärme"
    if k == "oel" or (k != "keiner" and cfg.get("oel_aktiv")):
        return float(cfg.get("oelpreis") or 0) / (_f(cfg, "oel_kwh_liter", 10) * _f(cfg, "kesselwirkungsgrad", 85) / 100), "Öl"
    if cfg.get("kamin_aktiv"):
        return float(cfg.get("holzpreis_rm") or 0) / (_f(cfg, "holz_kwh_rm", 2100) * _f(cfg, "kamin_wirkungsgrad", 75) / 100), "Holz"
    return float(cfg.get("oelpreis") or 0) / (_f(cfg, "oel_kwh_liter", 10) * _f(cfg, "kesselwirkungsgrad", 85) / 100), "Öl"


def kessel_kw(cfg: dict[str, Any]) -> float:
    """Wärmeleistung der Zusatzheizung, solange sie läuft (kW)."""
    if str(cfg.get("kessel") or "") == "oel":
        return _f(cfg, "oel_duese_lh", 2) * _f(cfg, "oel_kwh_liter", 10) * _f(cfg, "kesselwirkungsgrad", 85) / 100
    return _f(cfg, "gas_leistung_kw", 15)


def drossel(watt: float, minw: float, temp: float | None, ab: float, bis: float) -> float:
    """Leistung zwischen ab und bis (°C) linear von watt auf minw zurücknehmen."""
    if temp is None or bis <= ab or temp <= ab:
        return watt
    if temp >= bis:
        return min(watt, minw)
    return min(watt, watt - (temp - ab) / (bis - ab) * (watt - minw))
