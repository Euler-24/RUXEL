import pytest
from app.engine import innovation as I


@pytest.mark.parametrize("n,pts", [(0, 40), (1, 25), (2, 15), (3, 5), (4, 0), (9, 0)])
def test_points_solutions(n, pts):
    assert I.points_solutions(n) == pts


def test_bandes_fonctionnalites():
    ex = {"statut": "existante", "niveau": 1}
    imp = {"statut": "nouvelle", "importance": "importante", "niveau": 0}
    moy = {"statut": "nouvelle", "importance": "moins_importante", "niveau": 1}
    assert I.points_fonctionnalite(ex) == 7 and I.points_fonctionnalite(imp) == 40 and I.points_fonctionnalite(moy) == 40
    assert I.points_fonctionnalite({"statut": "nouvelle", "importance": "pas_importante", "niveau": 1}) == 10


def test_total_jamais_au_dessus_de_100():
    f = [{"statut": "nouvelle", "importance": "importante", "niveau": 1}]
    assert I.construire([], f, "x")["score_nouveaute"] == 100


def test_differenciation_retient_la_meilleure():
    fs = [{"statut": "existante", "niveau": 0.5}, {"statut": "nouvelle", "importance": "moins_importante", "niveau": 0.5}]
    assert I.points_differenciation(fs) == 30


def test_construire_forme():
    r = I.construire([{"nom": "A", "note": ""}, {"nom": "B", "note": ""}], [{"nom": "f", "statut": "existante", "niveau": 0.5}], "c")
    assert r["solutions_identiques"]["nombre"] == 2 and r["solutions_identiques"]["points"] == 15 and r["differenciation"]["fonctionnalites"][0]["points"] == 4
