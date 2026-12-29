"""Politiques de remise : le pattern Strategy (TP3, étape 5)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Protocol

from soukconnect.code_promo import CodePromo
from soukconnect.outils import arrondir


class PolitiqueRemise(Protocol):
    def appliquer(self, montant: Decimal) -> Decimal:
        """Renvoie le montant après remise."""


class SansRemise:
    def appliquer(self, montant: Decimal) -> Decimal:
        return montant


class RemiseRamadan:
    TAUX = Decimal("0.15")

    def appliquer(self, montant: Decimal) -> Decimal:
        return arrondir(montant * (1 - self.TAUX))


class RemisePro:
    TAUX = Decimal("0.10")

    def appliquer(self, montant: Decimal) -> Decimal:
        return arrondir(montant * (1 - self.TAUX))


@dataclass(frozen=True)
class RemiseCodePromo:
    code_promo: CodePromo
    aujourd_hui: date

    def appliquer(self, montant: Decimal) -> Decimal:
        remise = self.code_promo.remise(montant, self.aujourd_hui)
        return arrondir(max(Decimal("0.00"), montant - remise))
