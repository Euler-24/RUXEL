import time
import pytest
from app.errors import AppError
from app.services import terrain_service as T

ENTETE = "date,type,segment,reussite,satisfaction,intention_achat,quantite,montant_F\n"
LIGNES = (["2026-09-05,essai,Mairie,oui,80,,,"] * 8 + ["2026-09-12,essai,Mairie,non,40,,,"] * 2 +
          ["2026-10-03,enquete,Campus,,70,oui,,"] * 6 + ["2026-10-04,enquete,Campus,,60,non,,"] * 4 +
          ["2026-10-20,precommande,Mairie,,,,10,1400000"] * 3 + ["2026-11-02,vente,Mairie,,,,5,700000"] * 2)
CSV = ENTETE + "\n".join(LIGNES)


def test_statistiques_terrain():
    t = T.agreger(T.lire(CSV, "t.csv"), "t.csv", False)
    assert t["n"] == 25 and t["essais"]["n"] == 10 and t["essais"]["reussite_pct"] == 80.0
    assert t["enquete"]["intention_pct"] == 60.0 and t["precommandes"]["n"] == 3 and t["precommandes"]["montant_total"] == 4200000
    assert t["prix_moyen"] == 140000 and t["periode"] == {"debut": "2026-09-05", "fin": "2026-11-02"}
    assert [m["mois"] for m in t["par_mois"]] == ["2026-09", "2026-10", "2026-11"] and t["par_mois"][-1]["precommandes_cumul"] == 3
    assert t["confiance"] == "basse" and any("30 observations" in a for a in t["avertissements"])


@pytest.mark.parametrize("contenu", ["date,type\n2026-01-01,inconnu", "date,type\nhier,essai", "type\nessai", "date,type,satisfaction\n2026-01-01,essai,150"])
def test_fichiers_refuses(contenu):
    with pytest.raises(AppError) as e:
        T.lire(contenu, "x.csv")
    assert e.value.code == "PREUVES_INVALIDES"


def test_dossier_sans_puis_avec_preuves(client):
    a = client.post("/api/analyze", json={"description": "Une poubelle intelligente qui prévient la mairie", "pays": "Bénin", "budget": 2000000}).json()
    pid = a["projet_id"]
    client.post("/api/originality", json={"projet_id": pid}); client.post("/api/variants", json={"projet_id": pid})
    corps = {"domaine": a["domaine"], "variante_id": "A", "parametres": {"quantite": 40}, "client_type": {"id": "mairie"}}
    sid = client.post("/api/simulate", json={**corps, "projet_id": pid}).json()["simulation_id"]
    for _ in range(50):
        if client.get(f"/api/simulations/{sid}").json()["statut"] == "termine": break
        time.sleep(0.05)
    d = client.get(f"/api/projets/{pid}/dossier", params={"simulation_id": sid}).json()
    assert d["terrain"] is None and d["comparaison"][0]["lecture"] == "Pas de donnée terrain" and d["simulation"]["produits"] == 40
    assert any("Aucune preuve terrain" in x for x in d["avertissements"])
    t = client.post("/api/preuves", json={"projet_id": pid, "nom_fichier": "exemple-fictif.csv", "contenu": CSV, "exemple": True}).json()
    assert t["exemple"] and t["n"] == 25
    d = client.get(f"/api/projets/{pid}/dossier", params={"simulation_id": sid}).json()
    assert d["avertissements"][0].startswith("DONNÉES D'EXEMPLE FICTIVES")
    sat = d["comparaison"][0]
    assert sat["observe"] is not None and sat["lecture"] in ("Cohérent", "Écart modéré", "Écart important")
    assert client.delete(f"/api/projets/{pid}/preuves").json() == {"ok": True}
    assert client.get(f"/api/projets/{pid}/dossier", params={"simulation_id": sid}).json()["terrain"] is None


def test_dossier_simulation_inconnue(client):
    pid = client.post("/api/analyze", json={"description": "Une idée de projet assez longue", "pays": "Bénin", "budget": 1}).json()["projet_id"]
    assert client.get(f"/api/projets/{pid}/dossier", params={"simulation_id": "s_x"}).json()["erreur"]["code"] == "SIMULATION_INTROUVABLE"
