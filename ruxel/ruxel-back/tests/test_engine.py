from app import engine
CTX = {"score_nouveaute": 67, "nb_solutions": 2, "budget": 10**9}


def sim(profil, params=None, conception=300000, cu=70000, ctx=None, client=None):
    return engine.simuler(profil, params or {}, profil["clients_types"], client, conception, cu, ctx or CTX)


def test_prix_monte_demande_baisse(profils):
    p = profils["produit_physique"]
    assert sim(p, {"prix": 100000})["demande"] > sim(p, {"prix": 300000})["demande"]


def test_qualite_monte_score_monte(profils):
    p = profils["produit_physique"]
    assert sim(p, {"qualite": 90})["score"] > sim(p, {"qualite": 30})["score"]


def test_plus_de_solutions_existantes_score_baisse(profils):
    p = profils["produit_physique"]
    a = sim(p, ctx={**CTX, "nb_solutions": 0})["score"]
    b = sim(p, ctx={**CTX, "nb_solutions": 4})["score"]
    assert a > b


def test_ventes_plafonnees_par_la_production(profils):
    r = sim(profils["produit_physique"], {"quantite": 20})
    assert r["ventes"] <= 20 and r["produits"] == 20 and r["demande"] > r["ventes"]


def test_stock_invendu_coute_cher(profils):
    p = profils["produit_physique"]
    petit, gros = sim(p, {"quantite": 20}), sim(p, {"quantite": 500})
    assert gros["cout_total"] > petit["cout_total"] and gros["ventes"] >= petit["ventes"]


def test_cout_unitaire_vient_de_la_variante(profils):
    p = profils["produit_physique"]
    assert sim(p, cu=40000)["cout_total"] < sim(p, cu=90000)["cout_total"]


def test_prix_par_defaut_cout_plus_benefice(profils):
    from app.engine import core
    assert core.fusion(profils["produit_physique"], {}, 45000)["prix"] == 45000 + 80000


def test_meme_entree_meme_resultat(profils):
    p = profils["application"]
    assert sim(p, cu=200) == sim(p, cu=200)


def test_cout_au_dessus_du_budget_jamais_go(profils):
    for p in profils.values():
        r = sim(p, ctx={**CTX, "budget": 1000})
        assert r["verdict"] != "go" and r["score"] <= 64


def test_verdicts_extremes(profils):
    p = profils["produit_physique"]
    assert sim(p, {"quantite": 20}, ctx={**CTX, "budget": 2_000_000})["verdict"] == "go"
    assert sim(p, {"prix": 300000, "qualite": 40, "marketing": 0})["verdict"] == "stop"


def test_application_capacite_mensuelle(profils):
    p = profils["application"]
    bas, haut = sim(p, {"quantite": 200}, cu=200), sim(p, {"quantite": 20000}, cu=200)
    assert bas["ventes"] < haut["ventes"] and bas["produits"] == 200 * 12
