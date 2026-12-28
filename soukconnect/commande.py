"""Commande polymorphe .

La commande ne connaît que des abstractions : `Produit` pour les lignes,
`PolitiqueRemise` pour la remise, `MoyenPaiement` pour le paiement.
Aucun `isinstance` : ajouter un type de produit, une remise ou un moyen
de paiement ne demande aucune modification ici.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum

from soukconnect.client import Client
from soukconnect.exceptions import PanierVide, StockInsuffisant, TransitionInterdite
from soukconnect.outils import arrondir
from soukconnect.paiement import MoyenPaiement, PaiementLivraison, RecuPaiement
from soukconnect.panier import Panier
from soukconnect.produit import Produit
from soukconnect.remise import PolitiqueRemise, SansRemise

SEUIL_LIVRAISON_GRATUITE = Decimal("500")
FRAIS_LIVRAISON = Decimal("35")


class StatutCommande(Enum):
    EN_ATTENTE = "en_attente"
    PAYEE = "payee"
    EXPEDIEE = "expediee"
    LIVREE = "livree"
    ANNULEE = "annulee"


TRANSITIONS: dict[StatutCommande, set[StatutCommande]] = {
    StatutCommande.EN_ATTENTE: {StatutCommande.PAYEE, StatutCommande.ANNULEE},
    StatutCommande.PAYEE: {StatutCommande.EXPEDIEE, StatutCommande.ANNULEE},
    StatutCommande.EXPEDIEE: {StatutCommande.LIVREE},
    StatutCommande.LIVREE: set(),
    StatutCommande.ANNULEE: set(),
}


@dataclass
class LigneCommande:
    """Une ligne de commande, avec le prix figé au moment de la commande."""

    produit: Produit
    prix_unitaire: Decimal
    quantite: int

    @property
    def sous_total(self) -> Decimal:
        return self.prix_unitaire * self.quantite


class Commande:
    _compteur = itertools.count(1)

    def __init__(
        self,
        client: Client,
        lignes: list[LigneCommande],
        remise: PolitiqueRemise | None = None,
    ) -> None:
        if not lignes:
            raise PanierVide("Une commande contient au moins une ligne")
        self._numero = f"SC-{next(Commande._compteur):04d}"
        self._client = client
        self._lignes = list(lignes)
        self._remise: PolitiqueRemise = remise or SansRemise()
        self._recu: RecuPaiement | None = None
        self._statut = StatutCommande.EN_ATTENTE
        self._historique: list[tuple[StatutCommande, datetime]] = [
            (StatutCommande.EN_ATTENTE, datetime.now())
        ]

    @classmethod
    def depuis_panier(
        cls, panier: Panier, remise: PolitiqueRemise | None = None
    ) -> Commande:
        """Crée la commande depuis un panier, en réservant chaque produit.

        Si un produit manque, les réservations déjà faites sont libérées
        et l'exception est relancée : pas de réservation à moitié faite.
        """
        if panier.est_vide():
            raise PanierVide("Impossible de commander avec un panier vide")
        lignes: list[LigneCommande] = []
        reservees: list[LigneCommande] = []
        try:
            for ligne in panier.lignes:
                ligne.produit.reserver(ligne.quantite)
                ligne_commande = LigneCommande(
                    produit=ligne.produit,
                    prix_unitaire=ligne.produit.prix,
                    quantite=ligne.quantite,
                )
                lignes.append(ligne_commande)
                reservees.append(ligne_commande)
        except StockInsuffisant:
            for ligne_commande in reservees:
                ligne_commande.produit.liberer(ligne_commande.quantite)
            raise
        commande = cls(panier.client, lignes, remise)
        panier.vider()
        return commande

    # -- propriétés -----------------------------------------------------------

    @property
    def numero(self) -> str:
        return self._numero

    @property
    def client(self) -> Client:
        return self._client

    @property
    def lignes(self) -> tuple[LigneCommande, ...]:
        return tuple(self._lignes)

    @property
    def statut(self) -> StatutCommande:
        return self._statut

    @property
    def historique(self) -> tuple[tuple[StatutCommande, datetime], ...]:
        return tuple(self._historique)

    @property
    def recu(self) -> RecuPaiement | None:
        return self._recu

    # -- montants et délai, tous polymorphes -----------------------------------

    def sous_total(self) -> Decimal:
        return sum((ligne.sous_total for ligne in self._lignes), Decimal("0"))

    def sous_total_apres_remise(self) -> Decimal:
        """La remise s'applique aux produits, avant les frais de livraison."""
        return self._remise.appliquer(self.sous_total())

    def poids_total(self) -> Decimal:
        return sum(
            (ligne.produit.poids_kg * ligne.quantite for ligne in self._lignes),
            Decimal("0"),
        )

    def frais_livraison(self) -> Decimal:
        # Commande 100 % numérique : rien à expédier, livraison gratuite.
        if self.poids_total() == 0:
            return Decimal("0")
        if self.sous_total() > SEUIL_LIVRAISON_GRATUITE:
            return Decimal("0")
        return FRAIS_LIVRAISON

    def total(self) -> Decimal:
        return arrondir(self.sous_total_apres_remise() + self.frais_livraison())

    def delai_livraison_jours(self) -> int:
        """Le produit le plus lent décide du délai de toute la commande."""
        return max(
            (ligne.produit.delai_livraison_jours() for ligne in self._lignes),
            default=0,
        )

    # -- cycle de vie ------------------------------------------------------------

    def _verifier_transition(self, nouveau: StatutCommande) -> None:
        if nouveau not in TRANSITIONS[self._statut]:
            raise TransitionInterdite(
                f"Transition {self._statut.value} -> {nouveau.value} interdite"
            )

    def _changer_statut(self, nouveau: StatutCommande) -> None:
        self._verifier_transition(nouveau)
        self._statut = nouveau
        self._historique.append((nouveau, datetime.now()))

    def payer(self, moyen: MoyenPaiement | None = None) -> RecuPaiement:
        """Paie avec le moyen donné, quel qu'il soit.

        La transition est vérifiée avant le débit, et le statut ne change
        qu'après un paiement réussi : un refus laisse la commande intacte.
        """
        self._verifier_transition(StatutCommande.PAYEE)
        moyen_effectif = moyen if moyen is not None else PaiementLivraison()
        recu = moyen_effectif.payer(self.total())
        self._recu = recu
        self._changer_statut(StatutCommande.PAYEE)
        return recu

    def expedier(self) -> None:
        self._changer_statut(StatutCommande.EXPEDIEE)

    def livrer(self) -> None:
        self._changer_statut(StatutCommande.LIVREE)

    def annuler(self) -> None:
        self._changer_statut(StatutCommande.ANNULEE)
        for ligne in self._lignes:
            ligne.produit.liberer(ligne.quantite)
