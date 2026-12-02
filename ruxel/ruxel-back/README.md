# Ruxel – Backend (FastAPI)

## Lancer
```
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows : copy .env.example .env
uvicorn app.main:app --reload --port 8000
```
- Documentation et tests des routes : http://localhost:8000/docs
- Vérification : http://localhost:8000/api/health
- Tests : `python -m pytest -q`

## Brancher le front
Dans `ruxel-front/.env` : `VITE_USE_MOCK=false` et `VITE_API_URL=http://localhost:8000`, puis relancer `npm run dev`.

## Activer Claude Sonnet 5.5 (via RodiumAi)
Dans `.env` : `RODIUM_API_KEY=rd_sk_...` (clé créée sur https://www.rodiumai.io/dashboard/api-keys, compte alimenté en RODI) et `MODE_SECOURS=false`.
Le modèle est `RODIUM_MODEL=anthropic/claude-sonnet-5-5` ; les appels passent par `https://api.rodiumai.io/v1/chat/completions` (`RODIUM_BASE_URL` pour changer l'adresse).
Sans clé, ou en cas d'échec (réseau, JSON invalide après un nouvel essai), les réponses de secours de `app/fallback_data/` sont utilisées.

## Ajouter un domaine
Ajouter un fichier JSON dans `app/profiles/` (rôles : prix, cout_unitaire, cout_fixe, concurrence, marketing, duree, taille_marche, qualite). Il est vérifié au démarrage.
Les valeurs des profils sont des exemples de structure : remplacez-les par des chiffres réels sourcés.

## Réglages du score
`app/engine/reglages.py` : pondérations, seuils (Go 65, Pivot 40), plafond de budget, graine.

## Contrat mis à jour (grille du cahier)
- **Originalité** (`POST /api/originality`) : l'IA ne donne plus de score. Elle liste les solutions identiques déjà vendues dans le pays et les fonctionnalités (statut, importance, niveau). Le score est calculé dans `app/engine/innovation.py` :
  40 pts max (0 solution = 40, 1 = 25, 2 = 15, 3 = 5, 4 et + = 0) + 60 pts max de différenciation (existante 0–7, nouvelle importante 40–60, moins importante 20–40, pas importante 0–10).
  **Ce barème doit rester identique à `ruxel-front/src/config/baremes.js`.**
- **Variantes** : chaque variante a un `cout_conception` et un `cout_unitaire` (modifiables par `PATCH /api/variants/{id}`).
- **Paramètres du test** (profils JSON) : `qualite` (0–100, trois niveaux côté front), `prix` (= coût unitaire de la variante + bénéfice), `quantite` (produits réalisés ; pour une application : capacité de commandes par mois), `marketing`.
  Produit physique : tout le stock est payé, les ventes sont plafonnées par le stock. Application : le coût n'est payé que sur les commandes réalisées.
- **Score** : le score d'innovation (10 %) pèse sur le score final et sur la demande ; le nombre de solutions existantes réduit la demande. Voir `app/engine/reglages.py`.
- **Source de vérité** : le score d'innovation et le budget viennent du projet enregistré côté serveur, pas du navigateur.

## Import des données du porteur d'idée
`POST /api/population` avec `{projet_id, nom_fichier, contenu}` (contenu = texte d'un JSON ou d'un CSV, 2 Mo max).
- Colonnes reconnues : `segment`, `sensibilite_prix` (0–100), `exigence` (0–100), `usage_semaine` (≥ 0). Une colonne absente prend la valeur moyenne du profil, avec un avertissement.
- Un segment devient un client type ; son effectif devient le nombre de clients potentiels.
- Confiance : « moyenne » si chaque segment compte au moins 30 clients, sinon « basse ».
- La réponse contient `id` à renvoyer dans `population_id` pour `/api/preview` et `/api/simulate`.
- Sans import, la base fictive du profil JSON est utilisée. Le générateur mathématique de population n'est pas encore branché.

## Population fictive générée (plus de valeurs écrites à la main)
Les clients types (sensibilité au prix, exigence, usage) ne sont plus saisis dans les profils : ils sont **générés au démarrage** par `app/engine/population.py` (copule gaussienne, graine fixe 42) à partir du bloc `population` de chaque profil JSON (effectifs, pouvoir d'achat, exigence, usage, hétérogénéité).
- `GET /api/profiles/{domaine}/population` : résumé et statistiques par segment.
- `GET /api/profiles/{domaine}/population.csv` : la base complète, une ligne par client.
- Sans fichier importé, c'est cette base qui est utilisée (confiance « basse »). Un fichier importé la remplace.
- Les effectifs et les paramètres des profils (sauf les 77 communes du Bénin) sont des hypothèses à remplacer par des sources.

## Dossier investisseur et preuves terrain
- `POST /api/preuves` `{projet_id, nom_fichier, contenu, exemple}` : importe les observations du prototype (CSV ou JSON). Colonnes obligatoires : `date`, `type` (essai, enquete, precommande, vente) ; optionnelles : `segment`, `lieu`, `reussite`, `satisfaction` (0-100), `intention_achat`, `quantite`, `montant_F`.
- `DELETE /api/projets/{projet_id}/preuves` : retire les preuves.
- `GET /api/projets/{projet_id}/dossier?simulation_id=...` : simulation, innovation, statistiques terrain (par mois et par segment), écarts simulation / terrain et avertissements.
- Aucune donnée terrain n'est inventée par le serveur. Un fichier marqué `exemple: true` déclenche un bandeau « DONNÉES D'EXEMPLE FICTIVES » dans le dossier.
