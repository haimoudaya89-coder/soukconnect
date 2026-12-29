from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from soukconnect.exceptions import CodePromoInvalide
from soukconnect.outils import arrondir

_CODE_RE = re.compile(r"^[A-Z0-9]{4,20}$")


@dataclass(frozen=True)
class CodePromo:
    code: str
    pourcentage: int
    date_expiration: date | None = None
    expire_le: date | None = None
    montant_minimum: Decimal | None = None

    def __post_init__(self) -> None:
        code_normalise = self.code.strip().upper()
        if not _CODE_RE.match(code_normalise):
            raise ValueError(
                "Le code promo doit contenir entre 4 et 20 caractères (A-Z, 0-9)."
            )
        if not (1 <= self.pourcentage <= 50):
            raise ValueError("Le pourcentage doit être compris entre 1 et 50.")

        date_limite = self.expire_le if self.expire_le is not None else self.date_expiration
        object.__setattr__(self, "code", code_normalise)
        object.__setattr__(self, "date_expiration", date_limite)
        object.__setattr__(self, "expire_le", date_limite)
        if self.montant_minimum is not None:
            object.__setattr__(
                self, "montant_minimum", arrondir(Decimal(str(self.montant_minimum)))
            )

    def remise(self, sous_total: Decimal, aujourd_hui: date) -> Decimal:
        date_limite = self.expire_le if self.expire_le is not None else self.date_expiration
        if date_limite is not None and aujourd_hui > date_limite:
            raise CodePromoInvalide("Code promo expiré.")

        sous_total_dec = Decimal(str(sous_total))
        if self.montant_minimum is not None and sous_total_dec < self.montant_minimum:
            raise CodePromoInvalide("Montant minimum non atteint.")

        montant_remise = sous_total_dec * Decimal(self.pourcentage) / Decimal("100")
        return arrondir(montant_remise)
