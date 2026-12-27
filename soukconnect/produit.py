"""Les produits vendus par les coopératives : une hiérarchie de classes."""
from __future__ import annotations

import re
from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP
from typing import TYPE_CHECKING

from soukconnect.exceptions import QuantiteInvalide, StockInsuffisant

if TYPE_CHECKING:
    from soukconnect.cooperative import Cooperative

DELAI_EXPEDITION_JOURS = 3

# SKU : 3 lettres majuscules, un tiret, puis 2 à 4 chiffres (ex. ARG-250).
MOTIF_SKU = re.compile(r"^[A-Z]{3}-[0-9]{2,4}$")


def arrondir(montant: Decimal) -> Decimal:
    """Arrondit un montant monétaire à 2 décimales."""
    return montant.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def verifier_quantite(quantite: int) -> None:
    """Lève QuantiteInvalide si la quantité n'est pas un entier strictement positif."""
    if isinstance(quantite, bool) or not isinstance(quantite, int) or quantite <= 0:
        raise QuantiteInvalide(quantite)


class Produit(ABC):
    """Produit générique : on ne peut pas l'instancier directement."""

    def __init__(
        self,
        sku: str,
        nom: str,
        prix: Decimal,
        cooperative: Cooperative | None = None,
    ) -> None:
        if not isinstance(sku, str) or not MOTIF_SKU.match(sku):
            raise ValueError(f"SKU invalide : {sku!r}")
        self._sku = sku
        self.nom = nom
        self.prix = prix
        self._cooperative = cooperative

    @property
    def sku(self) -> str:
        return self._sku

    @property
    def nom(self) -> str:
        return self._nom

    @nom.setter
    def nom(self, valeur: str) -> None:
        if not isinstance(valeur, str) or not valeur.strip():
            raise ValueError("Le nom du produit ne peut pas être vide")
        self._nom = valeur.strip()

    @property
    def prix(self) -> Decimal:
        return self._prix

    @prix.setter
    def prix(self, valeur: Decimal) -> None:
        if not isinstance(valeur, Decimal):
            raise TypeError("Le prix doit être un Decimal")
        if valeur <= 0:
            raise ValueError("Le prix doit être strictement positif")
        self._prix = arrondir(valeur)

    @property
    def cooperative(self) -> Cooperative | None:
        return self._cooperative

    @property
    @abstractmethod
    def poids_kg(self) -> Decimal:
        """Poids unitaire du produit, en kilogrammes."""

    @abstractmethod
    def delai_livraison_jours(self) -> int:
        """Délai de livraison, en jours."""

    def est_disponible(self, quantite: int) -> bool:
        return True

    def verifier_disponibilite(self, quantite: int) -> None:
        if not self.est_disponible(quantite):
            raise StockInsuffisant(self._sku, quantite, 0)

    def reserver(self, quantite: int) -> None:
        verifier_quantite(quantite)
        self.verifier_disponibilite(quantite)

    def liberer(self, quantite: int) -> None:
        verifier_quantite(quantite)

    def valeur_stock(self) -> Decimal:
        return Decimal("0")

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(sku={self._sku!r}, "
            f"nom={self._nom!r}, prix={self._prix!r})"
        )

    def __eq__(self, autre: object) -> bool:
        if not isinstance(autre, Produit):
            return NotImplemented
        return self._sku == autre._sku

    def __hash__(self) -> int:
        return hash(self._sku)


class ProduitEnStock(Produit):
    """Produit stocké : la disponibilité dépend du stock."""

    def __init__(
        self,
        sku: str,
        nom: str,
        prix: Decimal,
        stock: int = 0,
        cooperative: Cooperative | None = None,
        poids_kg: Decimal = Decimal("1"),
    ) -> None:
        super().__init__(sku, nom, prix, cooperative)
        if isinstance(stock, bool) or not isinstance(stock, int) or stock < 0:
            raise ValueError("Le stock doit être un entier positif ou nul")
        if not isinstance(poids_kg, Decimal):
            raise TypeError("Le poids doit être un Decimal")
        if poids_kg <= 0:
            raise ValueError("Le poids doit être strictement positif")
        self._stock = stock
        self._poids_kg = poids_kg

    @property
    def stock(self) -> int:
        return self._stock

    @property
    def poids_kg(self) -> Decimal:
        return self._poids_kg

    def delai_livraison_jours(self) -> int:
        return DELAI_EXPEDITION_JOURS

    def est_disponible(self, quantite: int) -> bool:
        verifier_quantite(quantite)
        return quantite <= self._stock

    def verifier_disponibilite(self, quantite: int) -> None:
        if quantite > self._stock:
            raise StockInsuffisant(self._sku, quantite, self._stock)

    def reserver(self, quantite: int) -> None:
        verifier_quantite(quantite)
        self.verifier_disponibilite(quantite)
        self._stock -= quantite

    def liberer(self, quantite: int) -> None:
        verifier_quantite(quantite)
        self._stock += quantite

    def reapprovisionner(self, quantite: int) -> None:
        verifier_quantite(quantite)
        self._stock += quantite

    def valeur_stock(self) -> Decimal:
        return arrondir(self._prix * self._stock)

    def __repr__(self) -> str:
        return (
            f"ProduitEnStock(sku={self._sku!r}, nom={self._nom!r}, "
            f"prix={self._prix!r}, stock={self._stock})"
        )


class ProduitSurMesure(Produit):
    """Produit fabriqué à la commande : pas de stock, toujours disponible."""

    def __init__(
        self,
        sku: str,
        nom: str,
        prix: Decimal,
        delai_fabrication_jours: int,
        poids_kg: Decimal,
        cooperative: Cooperative | None = None,
    ) -> None:
        if (
            isinstance(delai_fabrication_jours, bool)
            or not isinstance(delai_fabrication_jours, int)
            or delai_fabrication_jours < 1
        ):
            raise ValueError("Le délai de fabrication doit être d'au moins 1 jour")
        if not isinstance(poids_kg, Decimal):
            raise TypeError("Le poids doit être un Decimal")
        if poids_kg < 0:
            raise ValueError("Le poids ne peut pas être négatif")
        super().__init__(sku, nom, prix, cooperative)
        self._delai_fabrication_jours = delai_fabrication_jours
        self._poids_kg = poids_kg

    @property
    def delai_fabrication_jours(self) -> int:
        return self._delai_fabrication_jours

    @property
    def poids_kg(self) -> Decimal:
        return self._poids_kg

    def delai_livraison_jours(self) -> int:
        return self._delai_fabrication_jours + DELAI_EXPEDITION_JOURS


class ProduitNumerique(Produit):
    """Produit numérique : poids nul, livraison immédiate."""

    def __init__(
        self,
        sku: str,
        nom: str,
        prix: Decimal,
        cooperative: Cooperative | None = None,
    ) -> None:
        super().__init__(sku, nom, prix, cooperative)

    @property
    def poids_kg(self) -> Decimal:
        return Decimal("0")

    def delai_livraison_jours(self) -> int:
        return 0

