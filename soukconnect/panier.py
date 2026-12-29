"""Le panier : ce que le client s'apprête à commander."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from soukconnect.client import Client
from soukconnect.produit import Produit, verifier_quantite


@dataclass
class LignePanier:
    """Un produit et sa quantité dans le panier."""

    produit: Produit
    quantite: int

    def __post_init__(self) -> None:
        verifier_quantite(self.quantite)

    def sous_total(self) -> Decimal:
        """Sous-total de la ligne en Decimal."""
        return self.produit.prix * self.quantite

    def __repr__(self) -> str:
        return f"LignePanier({self.produit.sku!r}, quantite={self.quantite})"


class Panier:
    """Le panier d'un client.

    Le panier vérifie la disponibilité mais ne réserve pas le stock :
    la réservation a lieu quand la commande est passée.
    """

    def __init__(self, client: Client) -> None:
        self._client = client
        self._lignes: dict[str, LignePanier] = {}  # clé : SKU du produit

    @property
    def client(self) -> Client:
        return self._client

    @property
    def lignes(self) -> tuple[LignePanier, ...]:
        return tuple(self._lignes.values())

    def quantite_de(self, produit: Produit) -> int:
        """Quantité de ce produit dans le panier (0 s'il n'y est pas)."""
        ligne = self._lignes.get(produit.sku)
        return ligne.quantite if ligne is not None else 0

    def ajouter(self, produit: Produit, quantite: int = 1) -> None:
        """Ajoute ou cumule ; lève StockInsuffisant si le total dépasse le stock."""
        verifier_quantite(quantite)
        total = self.quantite_de(produit) + quantite
        produit.verifier_disponibilite(total)

        ligne = self._lignes.get(produit.sku)
        if ligne is not None:
            ligne.quantite = total
        else:
            self._lignes[produit.sku] = LignePanier(produit, total)

    def retirer(self, produit: Produit, quantite: int | None = None) -> None:
        """Retire une quantité, ou toute la ligne si quantite vaut None ; KeyError si absent."""
        sku = produit.sku
        ligne = self._lignes.get(sku)
        if ligne is None:
            raise KeyError(sku)

        if quantite is None:
            del self._lignes[sku]
            return

        verifier_quantite(quantite)
        restant = ligne.quantite - quantite
        if restant <= 0:
            del self._lignes[sku]
        else:
            ligne.quantite = restant

    def changer_quantite(self, produit: Produit, quantite: int) -> None:
        """Remplace la quantité d'un produit après vérification du stock (0 supprime la ligne)."""
        if quantite == 0:
            self._lignes.pop(produit.sku, None)
            return

        verifier_quantite(quantite)
        produit.verifier_disponibilite(quantite)
        self._lignes[produit.sku] = LignePanier(produit, quantite)

    def nombre_articles(self) -> int:
        """Nombre total d'articles (somme des quantités) dans le panier."""
        return sum((ligne.quantite for ligne in self._lignes.values()), 0)

    def sous_total(self) -> Decimal:
        """Somme des sous-totaux en Decimal."""
        return sum((ligne.sous_total() for ligne in self._lignes.values()), Decimal("0"))

    def est_vide(self) -> bool:
        """Indique si le panier ne contient aucune ligne."""
        return not self._lignes

    def vider(self) -> None:
        """Supprime toutes les lignes du panier."""
        self._lignes.clear()
