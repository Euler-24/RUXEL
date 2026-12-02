"""Moteur pur : pas de réseau, pas d'IA, pas de base de données."""
from . import clients, core, innovation, pistes, scene, scoring, usage


def evaluer(profil, params, client, conception, cout_unitaire, ctx, graine=42):
    """Calcul complet pour un client type : (métriques, usage, notation, valeurs)."""
    vals = core.fusion(profil, params, cout_unitaire)
    q = core.par_role(profil, vals).get("qualite", 50)
    us = usage.simuler(client, q, profil.get("duree_mois", 12))
    m = core.calculer(profil, vals, client, cout_unitaire, conception, ctx, us["rachat"], graine)
    return m, us, scoring.noter(m, ctx, us, q, client["exigence"]), vals


def apercu(profil, params, types, client_id, conception, cout_unitaire, ctx) -> dict:
    m, _, note, _ = evaluer(profil, params, clients.trouver(types, client_id), conception, cout_unitaire, ctx)
    return {"score": note["score"], "verdict": note["verdict"], "benefice": m["benefice"]}


def simuler(profil, params, types, client_id, conception, cout_unitaire, ctx, composant="—", variante_id="?", population=None, graine=42) -> dict:
    client = clients.trouver(types, client_id)
    m, us, note, vals = evaluer(profil, params, client, conception, cout_unitaire, ctx, graine)
    par_client = [{"id": c["id"], "nom": c["nom"], "score": evaluer(profil, params, c, conception, cout_unitaire, ctx, graine)[2]["score"]} for c in types]
    ev = lambda v: evaluer(profil, v, client, conception, cout_unitaire, ctx, graine)[2]["score"]
    suggestions = pistes.tester(profil, vals, note["score"], cout_unitaire, ev)
    pop = population or {"source": "fictive", "confiance": "basse"}
    f = lambda x: f"{x:,.0f}".replace(",", " ") + " F"
    roles = m["roles"]
    hyp = [{"nom": "Prix de vente", "valeur": f(roles["prix"]), "confiance": "moyenne"},
           {"nom": f"Coût unitaire (variante {variante_id})", "valeur": f(cout_unitaire), "confiance": "moyenne"},
           {"nom": "Qualité du matériel", "valeur": f"{round(roles.get('qualite', 50))} / 100", "confiance": "moyenne"},
           {"nom": "Comportement des clients", "valeur": f"Données fournies ({pop.get('n')} clients)" if pop["source"] == "fournie" else "Base fictive (modèle)", "confiance": pop["confiance"]}]
    return {"score": note["score"], "verdict": note["verdict"], "raisons": note["raisons"], "demande": m["demande"], "produits": m["produits"],
            "ventes": m["ventes"], "chiffre_affaires": m["ca"], "cout_total": m["cout"], "point_mort_mois": m["point_mort"],
            "roi": round(m["roi"], 2), "par_client_type": par_client, "risques": note["risques"], "hypotheses": hyp, "pistes": suggestions,
            "innovation": ctx["score_nouveaute"], "confiance_population": pop["confiance"],
            "scene": scene.construire(profil, m, us, composant, ctx),
            "_stats": {"clients_simules": max(100, m["taille"] * 5), "achats": m["demande"]}}
