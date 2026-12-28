from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import Decimal

from soukconnect.outils import arrondir


class PolitiqueRemise(ABC):
    @abstractmethod
    def appliquer(self, montant: Decimal) -> Decimal:
        """Applique la remise sur un montant et retourne le montant résultant."""


class SansRemise(PolitiqueRemise):
    def appliquer(self, montant: Decimal) -> Decimal:
        return arrondir(montant)
