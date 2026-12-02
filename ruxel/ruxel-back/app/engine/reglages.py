"""Seuils et pondérations du score, regroupés pour être affichés et modifiés."""
POIDS = {"rentabilite": 0.35, "demande": 0.25, "budget": 0.15, "innovation": 0.10, "risques": 0.10, "satisfaction": 0.05}
SEUIL_GO = 65
SEUIL_PIVOT = 40
PLAFOND_BUDGET = SEUIL_GO - 1   # coût > budget : jamais Go
GRAINE = 42
RAMPE_MOIS = 3.0                # vitesse d'adoption
SEMAINES_PAR_MOIS = 4.33
INNOV_BASE, INNOV_PENTE = 0.7, 0.6      # effet du score d'innovation sur la demande : 0,7 + 0,6 × score/100
CONC_PAR_SOLUTION = 0.12                # perte de demande par solution déjà vendue (4 maximum)
