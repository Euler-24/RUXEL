import pytest
from app.services import profile_service


def test_profils_valides(profils):
    assert {"produit_physique", "application", "general"} <= set(profils)


def test_profil_invalide_refuse(profils):
    p = {**profils["general"], "parametres": [{**profils["general"]["parametres"][2], "min": 10, "max": 5}]}
    with pytest.raises(ValueError):
        profile_service.verifier(p)


def test_role_obligatoire_absent_refuse(profils):
    p = {**profils["general"], "parametres": [x for x in profils["general"]["parametres"] if x["role"] != "quantite"]}
    with pytest.raises(ValueError):
        profile_service.verifier(p)


def test_role_inconnu_refuse(profils):
    p = {**profils["general"], "parametres": [{**profils["general"]["parametres"][0], "role": "magie"}]}
    with pytest.raises(ValueError):
        profile_service.verifier(p)
