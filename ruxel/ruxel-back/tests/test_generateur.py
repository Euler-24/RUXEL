import numpy as np
from app.engine import population as P


def test_matrice_de_correlation_valide():
    assert np.allclose(P.CORR, P.CORR.T) and np.all(np.linalg.eigvalsh(P.CORR) > 0)


def test_reproductible(profils):
    p = profils["produit_physique"]
    assert P.fictive(p) == P.fictive(p) and P.lignes(p) == P.lignes(p)


def test_clients_types_generes_et_bornes(profils):
    for p in profils.values():
        for t in p["clients_types"]:
            assert 0 < t["sensibilite_prix"] <= 100 and 0 < t["exigence"] < 100 and t["usage_semaine"] > 0 and t["n"] >= 1


def test_effectifs_et_lignes(profils):
    p = profils["produit_physique"]
    assert [t["n"] for t in p["clients_types"]] == [77, 25, 15] and len(P.lignes(p)) == 117


def test_correlation_obtenue_dans_le_bon_sens(profils):
    lg = P.lignes(profils["application"])
    besoin, satisf = np.array([x["besoin"] for x in lg]), np.array([x["satisfaction_actuelle"] for x in lg])
    assert np.corrcoef(besoin, satisf)[0, 1] < -0.3


def test_routes_population_fictive(client):
    r = client.get("/api/profiles/produit_physique/population").json()
    assert r["source"] == "fictive" and r["segments"] == 3
    csv = client.get("/api/profiles/produit_physique/population.csv")
    assert csv.status_code == 200 and csv.text.splitlines()[0].startswith("segment,") and len(csv.text.splitlines()) == 118
