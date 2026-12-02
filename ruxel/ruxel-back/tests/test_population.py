import pytest
from app.errors import AppError
from app.services import population_service as ps, store


def projet(c=None):
    return store.creer_projet(description="x" * 30, pays="Bénin", budget=1, domaine="produit_physique")


CSV = "segment;sensibilite_prix;exigence;usage_semaine\n" + "\n".join(f"Mairie;{60 + i % 3};70;7" for i in range(40)) + "\n" + "\n".join("Campus;80;40;5" for _ in range(5))


def test_csv_segments_et_confiance(client, profils):
    pid = projet()
    r = ps.importer(pid, "clients.csv", CSV, profils["produit_physique"])
    assert r["n"] == 45 and r["segments"] == 2 and r["confiance"] == "basse"
    assert any("Moins de 30" in a for a in r["avertissements"])
    m = next(t for t in r["clients_types"] if t["nom"] == "Mairie")
    assert m["n"] == 40 and 60 <= m["sensibilite_prix"] <= 62


def test_json_et_colonne_manquante(client, profils):
    pid = projet()
    contenu = '{"clients": [' + ",".join('{"segment":"A","exigence":50}' for _ in range(35)) + "]}"
    r = ps.importer(pid, "d.json", contenu, profils["produit_physique"])
    assert r["confiance"] == "moyenne" and any("sensibilite_prix" in a for a in r["avertissements"])


@pytest.mark.parametrize("contenu", ["", "pas un fichier valide", "[]", '[{"sensibilite_prix": 250}]'])
def test_fichiers_invalides(client, profils, contenu):
    with pytest.raises(AppError) as e:
        ps.importer(projet(), "x.json", contenu, profils["produit_physique"])
    assert e.value.code == "POPULATION_INVALIDE"
