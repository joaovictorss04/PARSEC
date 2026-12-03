"""Balanço hídrico sequencial: observações diárias, valores em mm."""
from dataclasses import dataclass
from datetime import date
from math import exp, isfinite, log
from typing import Iterable


@dataclass(frozen=True)
class Observation:
    unit: str
    day: date
    rain: float
    etp: float
    cad: float


@dataclass(frozen=True)
class Balance:
    unit: str
    day: date
    rain: float
    arm: float
    alt: float
    etr: float
    deficit: float
    excess: float
    neg_ac: float


def simulate(observations: Iterable[Observation]) -> list[Balance]:
    """Calcula na ordem unidade/data; parte de ARM=CAD para cada unidade."""
    output: list[Balance] = []
    unit, last, cad, arm, neg_ac = None, None, 0.0, 0.0, 0.0
    for row in sorted(observations, key=lambda item: (item.unit, item.day)):
        if not row.unit.strip() or not all(
            isfinite(x) for x in (row.rain, row.etp, row.cad)
        ) or row.rain < 0 or row.etp < 0 or row.cad <= 0:
            raise ValueError(f"Valores inválidos para {row.unit!r} em {row.day}")
        if unit != row.unit:
            unit, last, cad, arm, neg_ac = row.unit, None, row.cad, row.cad, 0.0
        if last is not None and (row.day - last).days != 1:
            raise ValueError(f"Data duplicada ou lacuna em {row.unit!r}: {row.day}")
        if row.cad != cad:
            raise ValueError(f"CAD variável em {row.unit!r}: {row.day}")
        last = row.day
        rain = row.rain if row.rain >= 0.5 else 0.0
        net, previous = rain - row.etp, arm
        if net < 0.0:
            neg_ac += net
            arm = cad * exp(neg_ac / cad)
        elif net > 0.0:
            arm = min(cad, previous + net)
            neg_ac = cad * (log(arm) - log(cad)) if arm < cad else 0.0
        alt = arm - previous
        etr = row.etp if net >= 0.0 else min(row.etp, rain - alt)
        deficit = max(0.0, row.etp - etr)
        excess = max(0.0, net - alt) if arm == cad else 0.0
        output.append(Balance(unit, row.day, rain, arm, alt, etr, deficit, excess, neg_ac))
    return output
