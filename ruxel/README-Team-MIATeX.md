# RUXEL

**Testez votre idée avant de la lancer.**

## Le problème

Beaucoup d'entrepreneurs lancent un produit sans l'avoir testé. Une étude de marché coûte cher et prend du temps, et les données locales manquent. Les outils classiques (tableur, business plan) reposent sur les hypothèses d'une seule personne et sur un seul scénario.

## La solution

Ruxel est un simulateur d'idées. L'entrepreneur décrit son projet et obtient en quelques minutes une estimation de son innovation, une comparaison de variantes et un verdict clair : **Go**, **Pivot** ou **Stop**. Les résultats sont des estimations : Ruxel aide à décider quoi tester en premier, il ne remplace pas une étude de marché.

## Ce que fait le projet

- Estime l'innovation de l'idée sur 100, avec un barème écrit et des sources web citées.
- Compare des variantes de réalisation et leurs coûts.
- Permet de régler le prix, la qualité, la production et le marketing, avec un score qui bouge en direct.
- Simule la demande et rend un verdict, avec les raisons, les risques, le point mort et des pistes d'amélioration.
- Montre le marché, le prototype et son usage en 3D.
- Produit un dossier investisseur qui met la simulation à côté des preuves observées sur le terrain.

## Architecture

```
Front (Vue)  →  API (FastAPI)  →  Recherche web  →  IA (Claude)
                      │
                      └→  Barème d'innovation + Moteur de simulation  →  Résultat
```

- `ruxel-front/` : l'interface, une page par étape du parcours.
- `ruxel-back/` : l'API, le moteur de calcul, l'import des données et le dossier investisseur.

L'IA constate (solutions existantes, variantes). Le score et la simulation sont calculés par du code déterministe : mêmes paramètres, même résultat.

## Technologies

| Partie | Outils |
|--------|--------|
| Front | Vue 3, Vite, Vue Router, Pinia, Tailwind CSS, Three.js (3D), graphiques en SVG |
| Back | Python, FastAPI, Pydantic, NumPy, SciPy, httpx, pytest |
| IA | Claude Sonnet (via RodiumAi) |
| Recherche web | Tavily |
