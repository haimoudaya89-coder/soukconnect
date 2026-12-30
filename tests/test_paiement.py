from decimal import Decimal

import pytest

from soukconnect.exceptions import PaiementRefuse
from soukconnect.paiement import (
    PaiementCarte,
    PaiementLivraison,
    PaiementMobile,
    PaiementVirement,
    RecuPaiement,
)


def test_recu_paiement_frozen():
    recu = RecuPaiement(
        moyen="Virement bancaire",
        montant=Decimal("250.00"),
        reference="VIR-000001",
        encaisse=False,
    )
    assert recu.encaisse is False
    with pytest.raises((AttributeError, TypeError)):
        recu.encaisse = True  # type: ignore[misc]


def test_paiement_virement_reference_incrementale():
    virement = PaiementVirement()
    r1 = virement.payer(Decimal("100.00"))
    r2 = virement.payer(Decimal("200.00"))
    assert r1.reference != r2.reference
    assert r1.encaisse is False


def test_paiement_livraison_plafond():
    livraison = PaiementLivraison()
    recu = livraison.payer(Decimal("1500.00"))
    assert recu.encaisse is False

    with pytest.raises(PaiementRefuse):
        livraison.payer(Decimal("5000.00"))


def test_paiement_mobile_validation_et_recu():
    mobile = PaiementMobile("0612345678")
    recu = mobile.payer(Decimal("120.00"))
    assert recu.encaisse is True

    with pytest.raises(ValueError):
        PaiementMobile("0512345678")


def test_paiement_carte_si_disponible():
    class _PasserelleFake:
        def debiter(self, jeton: str, montant: Decimal) -> str:
            return "CB-OK-001"

    carte = PaiementCarte("4111111111111111", _PasserelleFake())
    recu = carte.payer(Decimal("80.00"))
    assert recu.montant == Decimal("80.00")
