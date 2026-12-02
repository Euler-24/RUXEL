import time

IDEE = {"description": "Une poubelle intelligente qui prévient la mairie quand elle est pleine", "pays": "Bénin", "budget": 2000000}


def parcours(c, idee=IDEE):
    a = c.post("/api/analyze", json=idee).json()
    pid = a["projet_id"]
    assert c.post("/api/originality", json={"projet_id": pid}).status_code == 200
    v = c.post("/api/variants", json={"projet_id": pid}).json()["variantes"]
    return a, pid, v


def test_health(client):
    assert client.get("/api/health").json()["statut"] == "ok"


def test_profils(client):
    assert len(client.get("/api/profiles").json()["profils"]) == 3
    assert client.get("/api/profiles/inconnu").json()["erreur"]["code"] == "DOMAINE_INCONNU"


def test_description_trop_courte(client):
    r = client.post("/api/analyze", json={**IDEE, "description": "court"})
    assert r.status_code == 422 and r.json()["erreur"]["code"] == "DESCRIPTION_TROP_COURTE"


def test_parcours_complet_poubelle(client):
    a, pid, v = parcours(client)
    assert a["domaine"] == "produit_physique" and len(v) == 3 and v[0]["cout_unitaire"] == 70000
    o = client.post("/api/originality", json={"projet_id": pid}).json()
    assert o["score_nouveaute"] == o["solutions_identiques"]["points"] + o["differenciation"]["points"] == 67
    p = client.patch("/api/variants/A", json={"cout_conception": 350000, "cout_unitaire": 60000, "composants": ["Cuir"]}).json()
    assert p["cout_conception"] == 350000 and p["cout_unitaire"] == 60000 and p["composants"] == ["Cuir"]
    corps = {"domaine": a["domaine"], "variante_id": "A", "parametres": {"prix": 150000, "qualite": 75, "quantite": 100, "marketing": 200000}, "client_type": {"id": "mairie"}}
    pv = client.post("/api/preview", json=corps).json()
    assert 0 <= pv["score"] <= 100 and pv["verdict"] in ("go", "pivot", "stop")
    sid = client.post("/api/simulate", json={**corps, "projet_id": pid}).json()["simulation_id"]
    for _ in range(50):
        e = client.get(f"/api/simulations/{sid}").json()
        if e["statut"] == "termine":
            break
        time.sleep(0.05)
    assert e["statut"] == "termine" and e["progression"] == 100
    r = client.get(f"/api/simulations/{sid}/resultat").json()
    assert r["score"] == pv["score"] and {"marche", "prototype", "utilisation"} <= set(r["scene"])
    assert r["scene"]["prototype"]["forme"] == "cylindre" and len(r["par_client_type"]) == 3
    assert r["produits"] == 100 and r["ventes"] <= 100 and r["innovation"] == 67 and r["confiance_population"] == "basse"


def test_cas_livraison(client):
    a, _, v = parcours(client, {**IDEE, "description": "Une application de livraison de repas pour étudiants à Cotonou"})
    assert a["domaine"] == "application" and v[0]["nom"] == "MVP mobile"


def test_resultat_avant_fin_et_ids_inconnus(client):
    assert client.get("/api/simulations/s_x/resultat").json()["erreur"]["code"] == "SIMULATION_INTROUVABLE"
    assert client.post("/api/preview", json={"domaine": "general", "variante_id": "Z"}).status_code == 404


def test_import_population_puis_simulation(client):
    _, pid, _ = parcours(client)
    csv = "segment,sensibilite_prix,exigence,usage_semaine\n" + "\n".join("Mairie,60,70,7" for _ in range(31))
    pop = client.post("/api/population", json={"projet_id": pid, "nom_fichier": "c.csv", "contenu": csv}).json()
    assert pop["source"] == "fournie" and pop["confiance"] == "moyenne" and pop["clients_types"][0]["n"] == 31
    corps = {"domaine": "produit_physique", "variante_id": "A", "parametres": {}, "client_type": {"id": "mairie"}, "population_id": pop["id"]}
    assert client.post("/api/preview", json=corps).status_code == 200
    sid = client.post("/api/simulate", json={**corps, "projet_id": pid}).json()["simulation_id"]
    for _ in range(50):
        if client.get(f"/api/simulations/{sid}").json()["statut"] == "termine":
            break
        time.sleep(0.05)
    r = client.get(f"/api/simulations/{sid}/resultat").json()
    assert r["confiance_population"] == "moyenne" and "31 clients" in r["hypotheses"][3]["valeur"]


def test_population_invalide_et_projet_inconnu(client):
    assert client.post("/api/population", json={"projet_id": "p_x", "contenu": "a,b\n1,2"}).json()["erreur"]["code"] == "PROJET_INTROUVABLE"
    _, pid, _ = parcours(client)
    assert client.post("/api/population", json={"projet_id": pid, "contenu": "n'importe quoi"}).json()["erreur"]["code"] == "POPULATION_INVALIDE"
