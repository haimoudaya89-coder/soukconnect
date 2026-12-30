import pytest

from soukconnect.actions_panier import (
    AjouterArticle,
    ChangerQuantite,
    Historique,
    RetirerArticle,
)
from soukconnect.pile import Pile


class FauxProduit:
    nom = "Amlou"


class FauxPanier:
    """Doublure du panier : retient seulement les quantités."""

    def __init__(self):
        self.lignes = {}

    def ajouter(self, produit, quantite):
        self.lignes[produit] = self.quantite_de(produit) + quantite

    def retirer(self, produit, quantite):
        self.lignes[produit] = self.quantite_de(produit) - quantite

    def quantite_de(self, produit):
        return self.lignes.get(produit, 0)


def test_pile_lifo():
    pile = Pile()
    pile.empiler(1)
    pile.empiler(2)
    assert pile.sommet() == 2
    assert len(pile) == 2
    assert pile.depiler() == 2
    pile.vider()
    assert pile.est_vide()


@pytest.mark.parametrize("operation", ["depiler", "sommet"])
def test_pile_vide_leve_une_erreur(operation):
    pile = Pile()
    with pytest.raises(IndexError):
        getattr(pile, operation)()


def test_ajouter_annuler_retablir():
    panier, produit, historique = FauxPanier(), FauxProduit(), Historique()
    historique.executer(AjouterArticle(panier, produit, 2))
    assert historique.peut_annuler()
    assert historique.annuler() == "Ajout de 2 × Amlou"
    assert panier.quantite_de(produit) == 0
    assert historique.peut_retablir()
    assert historique.retablir() == "Ajout de 2 × Amlou"
    assert panier.quantite_de(produit) == 2


def test_historique_vide():
    historique = Historique()
    assert historique.annuler() is None
    assert historique.retablir() is None


def test_nouvelle_action_efface_le_retablissement():
    panier, produit, historique = FauxPanier(), FauxProduit(), Historique()
    historique.executer(AjouterArticle(panier, produit))
    historique.annuler()
    historique.executer(AjouterArticle(panier, produit))
    assert not historique.peut_retablir()


@pytest.mark.parametrize("depart", [0, 3])
def test_retirer_article(depart):
    panier, produit = FauxPanier(), FauxProduit()
    panier.ajouter(produit, depart)
    action = RetirerArticle(panier, produit)
    action.executer()
    assert panier.quantite_de(produit) == 0
    action.annuler()
    assert panier.quantite_de(produit) == depart


@pytest.mark.parametrize("nouvelle", [1, 3, 5])
def test_changer_quantite(nouvelle):
    panier, produit = FauxPanier(), FauxProduit()
    panier.ajouter(produit, 3)
    action = ChangerQuantite(panier, produit, nouvelle)
    action.executer()
    assert panier.quantite_de(produit) == nouvelle
    action.annuler()
    assert panier.quantite_de(produit) == 3
